<script setup>
import { reactive, ref, watch } from 'vue'
import SystemSelect from './SystemSelect.vue'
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
  <main class="container">
    <h1>Cloud server price calculator</h1>
    <div v-for="field in fields" :key="field.key" class="row mt-md-3">
      <label :for="field.key" class="col-md-2 text-md-end">
        <img :src="field.icon" class="icon" alt="">{{ field.name }}:
      </label>
      <div class="col-7 col-md-5">
        <input v-model.number="config[field.key]" class="form-range" type="range"
               :aria-label="field.name" :min="field.min" :max="field.max">
      </div>
      <div class="col-5 col-md-3 col-lg-2">
        <div class="input-group">
          <input :id="field.key" class="form-control" type="number" :value="config[field.key]"
                 :min="field.min" :max="field.max"
                 @input="updateNumber($event.target, field)"
                 @blur="$event.target.value = config[field.key]">
          <span class="input-group-text">{{ field.unit }}</span>
        </div>
      </div>
    </div>
    <div class="row mt-md-3">
      <template v-for="(label, key) in switches" :key="key">
        <label class="col-5 col-lg-2 text-lg-end" :for="key">{{ label }}:</label>
        <div :class="key === 'secure_cloud' ? 'col-5 col-lg-2' : 'col-6 col-lg-4'">
          <input :id="key" v-model="config[key]" class="switch" role="switch" type="checkbox">
        </div>
      </template>
    </div>
    <div class="row mt-md-3">
      <label for="system" class="col-12 col-lg-2 text-lg-end">Operační systém:</label>
      <div class="col-12 col-lg-5">
        <SystemSelect v-model="config.os" :options="systems" />
      </div>
    </div>
    <div class="row mt-md-3">
      <div class="col-12 col-md-2 text-md-end"><img src="../icons/dollar-sign.svg" class="icon" alt="">Cena:</div>
      <div class="d-none d-md-block col-md-5"></div>
      <div class="col-12 col-md-auto text-center price" aria-live="polite">
        <div v-if="error" class="alert alert-danger">{{ error }} Další pokus za 5 sekund.</div>
        <output v-else-if="price !== null" class="alert alert-success">{{ price }} CZK/měsíc</output>
      </div>
    </div>
  </main>
</template>

<style>
body {
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
  -webkit-font-smoothing: antialiased;
  -moz-osx-font-smoothing: grayscale;
}
.container, .row { --bs-gutter-x: 30px; }
@media (min-width: 1200px) { .container { max-width: 1140px; } }
h1 { font-size: 2.5rem; }
.icon { width: 2em; height: 2em; margin-right: 10px; object-fit: contain; }
.form-control, .input-group-text { color: #495057; border-color: #ced4da; border-radius: .25rem; }
.form-range { height: 38px; padding: 0 12px; vertical-align: middle; }
.form-range::-webkit-slider-thumb { background: #007bff; }
.form-range::-moz-range-thumb { background: #007bff; }
.switch {
  appearance: none; position: relative; cursor: pointer; margin: 5px 0;
  width: 36px; height: 15px; border-radius: 30px; background: #c7e6c7;
}
.switch::after {
  content: ""; position: absolute; top: -3px; left: -3px; width: 20px; height: 20px;
  background: #a3d7a3; border-radius: 50%; box-shadow: 0 1px 5px #0002;
  transition: transform .15s, background-color .15s;
}
.switch:checked { background: #80c780; }
.switch:checked::after { background: #5cb85c; transform: translateX(21px); }
.alert { display: block; padding: .75rem 1.25rem; border-radius: .25rem; }
.price { min-height: 66px; font-variant-numeric: tabular-nums; }
.alert-success { color: #155724; background: #d4edda; border-color: #c3e6cb; }
</style>
