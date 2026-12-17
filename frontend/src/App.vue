<script setup>
import { reactive, ref, watch } from 'vue'
import cpu from '../icons/cpu.svg'
import ram from '../icons/ram.svg'
import disk from '../icons/hdd.svg'

const api = import.meta.env.DEV ? 'http://127.0.0.1:5000/' : 'https://be.bbocal.mejty.cz/'
const fields = [
  { key: 'cpu_count', name: 'CPU', icon: cpu, min: 1, max: 16, unit: 'vCPU' },
  { key: 'memory_size', name: 'RAM', icon: ram, min: 1, max: 64, unit: 'GB' },
  { key: 'disk_size', name: 'HDD', icon: disk, min: 10, max: 750, unit: 'GB' },
]
const switches = { secure_cloud: 'Secure cloud', disaster_recovery: 'Disaster recovery' }
const systems = ref([])
const price = ref(null)
const error = ref('')
const config = reactive({ secure_cloud: true, disaster_recovery: false, os: null })

function limit(value, field) {
  const n = Math.round(Number(value))
  return Number.isFinite(n) ? Math.min(field.max, Math.max(field.min, n)) : field.min
}

// Keep settings saved by the original Vue 2 calculator.
let saved = {}
try {
  saved = JSON.parse(localStorage.getItem('vm_props')) || {}
} catch { /* Storage may be disabled. */ }
for (const field of fields) config[field.key] = limit(saved[field.key], field)
for (const key of Object.keys(switches)) {
  if (typeof saved[key] === 'boolean') config[key] = saved[key]
}

function updateNumber(input, field) {
  if (input.value !== '' && input.validity.valid) config[field.key] = input.valueAsNumber
}

async function loadSystems() {
  error.value = ''
  try {
    const response = await fetch(api + 'os', { signal: AbortSignal.timeout(10000) })
    if (!response.ok) throw new Error()
    const options = await response.json()
    if (!Array.isArray(options) || !options.length) throw new Error()
    systems.value = options
    config.os = options.find(os => os.id === saved.os?.id) || options[0]
  } catch {
    error.value = 'Operační systémy se nepodařilo načíst.'
    setTimeout(loadSystems, 5000)
  }
}
loadSystems()

watch(config, (_, __, cleanup) => {
  if (!config.os) return
  const body = JSON.stringify(config)
  try { localStorage.setItem('vm_props', body) } catch { /* Optional storage. */ }
  price.value = null
  error.value = ''
  const controller = new AbortController()
  let timer = setTimeout(updatePrice, 180)
  cleanup(() => {
    clearTimeout(timer)
    controller.abort()
  })
  async function updatePrice() {
    try {
      const response = await fetch(api + 'price', {
        method: 'POST', headers: { 'Content-Type': 'application/json' }, body,
        signal: AbortSignal.any([controller.signal, AbortSignal.timeout(10000)]),
      })
      if (!response.ok) throw new Error()
      const result = await response.json()
      if (!Number.isFinite(result.price)) throw new Error()
      if (controller.signal.aborted) return
      price.value = result.price
      error.value = ''
    } catch {
      if (controller.signal.aborted) return
      error.value = 'Cenu se nepodařilo načíst.'
      timer = setTimeout(updatePrice, 5000)
    }
  }
})
</script>

<template>
  <main class="container py-3">
    <h1>Cloud server price calculator</h1>
    <div v-for="field in fields" :key="field.key" class="row align-items-center mt-3 gy-1">
      <label :for="field.key" class="col-md-2 text-md-end">
        <img :src="field.icon" class="icon" alt="">{{ field.name }}:
      </label>
      <div class="col-7 col-md-5">
        <input v-model.number="config[field.key]" class="form-range" type="range"
               :aria-label="field.name" :min="field.min" :max="field.max">
      </div>
      <div class="col-5 col-md-4 col-lg-3">
        <div class="input-group">
          <input :id="field.key" class="form-control" type="number" :value="config[field.key]"
                 :min="field.min" :max="field.max"
                 @input="updateNumber($event.target, field)"
                 @blur="$event.target.value = config[field.key]">
          <span class="input-group-text">{{ field.unit }}</span>
        </div>
      </div>
    </div>
    <div class="row mt-4">
      <div v-for="(label, key) in switches" :key="key" class="col-sm-6 col-lg-4">
        <label class="form-check form-switch">
          <input v-model="config[key]" class="form-check-input" role="switch" type="checkbox">
          {{ label }}
        </label>
      </div>
    </div>
    <div class="row align-items-center mt-3">
      <label for="system" class="col-md-2 text-md-end">Operační systém:</label>
      <div class="col-md-5 d-flex align-items-center">
        <img v-if="config.os" :src="config.os.icon" class="icon" alt="" referrerpolicy="no-referrer">
        <select id="system" v-model="config.os" class="form-select" :disabled="!systems.length">
          <option v-for="os in systems" :key="os.id" :value="os">{{ os.name }}</option>
        </select>
      </div>
    </div>
    <div class="row align-items-center mt-4">
      <div class="col-md-2 text-md-end"><img src="../icons/dollar-sign.svg" class="icon" alt="">Cena:</div>
      <div class="col-md-8 text-md-end" aria-live="polite">
        <div v-if="error" class="alert alert-danger">{{ error }} Další pokus za 5 sekund.</div>
        <output v-else-if="price === null" class="alert alert-warning">Načítám cenu…</output>
        <output v-else class="alert alert-success">{{ price }} CZK/měsíc</output>
      </div>
    </div>
  </main>
</template>

<style>
.icon { width: 2rem; height: 2rem; margin-right: .625rem; object-fit: contain; }
.form-switch .form-check-input:checked { background-color: #198754; border-color: #198754; }
output.alert { display: inline-block; margin: 0; }
</style>
