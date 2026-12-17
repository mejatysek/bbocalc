<script setup>
import { computed, ref } from 'vue'

const selected = defineModel()
const props = defineProps({ options: { type: Array, required: true } })
const open = ref(false)
const query = ref('')
const active = ref(0)
const input = ref(null)
const matches = computed(() => props.options.filter(os =>
  os.name.toLowerCase().includes(query.value.toLowerCase())
))

function close() {
  open.value = false
  query.value = ''
  active.value = 0
}

function choose(os) {
  if (os) selected.value = os
  input.value.blur()
  close()
}

function move(step) {
  const count = matches.value.length
  if (count) active.value = (active.value + step + count) % count
  open.value = true
}
</script>

<template>
  <div class="picker">
    <div v-if="selected && !query" class="selected" :class="{ faded: open }" aria-hidden="true">
      <img class="icon" :src="selected.icon" alt="" referrerpolicy="no-referrer">{{ selected.name }}
    </div>
    <input id="system" ref="input" v-model="query" role="combobox" autocomplete="off"
           aria-autocomplete="list" aria-controls="os-options" :aria-expanded="open"
           :aria-describedby="selected ? 'current-system' : undefined"
           :aria-activedescendant="open && matches[active] ? 'os-' + matches[active].id : undefined"
           :disabled="!options.length" @focus="open = true" @click="open = true" @blur="close"
           @input="active = 0; open = true" @keydown.down.prevent="move(1)"
           @keydown.up.prevent="move(-1)" @keydown.enter.prevent="choose(matches[active])"
           @keydown.esc.prevent="input.blur()">
    <span v-if="selected" id="current-system" class="visually-hidden">{{ selected.name }}</span>
    <ul v-show="open" id="os-options" role="listbox" aria-label="Operační systémy">
      <li v-for="(os, index) in matches" :id="'os-' + os.id" :key="os.id"
          role="option" :aria-selected="selected?.id === os.id" :class="{ active: index === active }"
          @mouseenter="active = index" @mousedown.prevent @click="choose(os)">
        <img :src="os.icon" class="icon" alt="" referrerpolicy="no-referrer">{{ os.name }}
      </li>
      <li v-if="!matches.length">Takový operační systém není k dispozici</li>
    </ul>
  </div>
</template>

<style scoped>
.picker { position: relative; color: #333; }
.picker::after {
  content: ""; position: absolute; right: 12px; top: 10px; width: 11px; height: 11px;
  border: solid rgba(60,60,60,.5); border-width: 0 3px 3px 0; transform: rotate(45deg);
  pointer-events: none;
}
input { background: transparent; width: 100%; height: 36px; padding: 0 26px 0 8px; border: 1px solid rgba(60,60,60,.26); border-radius: 4px; }
.selected { position: absolute; left: 8px; top: 5px; pointer-events: none; }
.selected .icon { width: 23px; height: 23px; }
.faded { opacity: .5; }
ul { position: absolute; z-index: 1; background: white; width: 100%; padding: 5px 0; list-style: none; border: 1px solid #ccc; box-shadow: 0 3px 6px #0002; }
li { padding: 10px 20px; display: flex; align-items: center; font-size: 1.25em; cursor: pointer; }
.active { color: white; background: #5897fb; }
</style>
