<!-- <script setup>
defineOptions({
  name: 'AppTextField',
  inheritAttrs: false,
})

const elementId = computed(() => {
  const attrs = useAttrs()
  const _elementIdToken = attrs.id || attrs.label
  
  return _elementIdToken ? `app-text-field-${ _elementIdToken }-${ Math.random().toString(36).slice(2, 7) }` : undefined
})

const label = computed(() => useAttrs().label)
</script>

<template>
  <div
    class="app-text-field flex-grow-1"
    :class="$attrs.class"
  >
    <VLabel
      v-if="label"
      :for="elementId"
      class="mb-1 text-body-2 text-high-emphasis"
      :text="label"
    />
    <VTextField
      v-bind="{
        ...$attrs,
        class: null,
        label: undefined,
        variant: 'outlined',
        id: elementId,
      }"
    >
      <template
        v-for="(_, name) in $slots"
        #[name]="slotProps"
      >
        <slot
          :name="name"
          v-bind="slotProps || {}"
        />
      </template>
    </VTextField>
  </div>
</template> -->

<script setup>
import { computed, useAttrs } from 'vue'
import { VTextField, VLabel } from 'vuetify/components'
 
defineOptions({
  name: 'AppTextField',
  inheritAttrs: false,
})
 
const attrs = useAttrs()
 
// Generate a unique ID from label or id attr
const elementId = computed(() => {
  const token = attrs.id || attrs.label
  return token ? `app-text-field-${token}-${Math.random().toString(36).slice(2, 7)}` : undefined
})
 
// Detect if "required" exists in the rules
const isRequired = computed(() =>
  attrs.rules?.some(rule => typeof rule === 'function' && rule?.toString().includes('required'))
)
 
// Label value
const label = computed(() => attrs.label || '')
</script>
 
<template>
  <div class="app-text-field flex-grow-1" :class="$attrs.class">
    <VLabel
      v-if="label"
      :for="elementId"
      class="mb-1 text-body-2 text-high-emphasis text-wrap"
      style="line-height: 15px"
    >
      {{ label.replace('*', '') }}
      <span v-if="isRequired" style="color: red; font-size: 15px !important;">*</span>
    </VLabel>
 
    <VTextField
      v-bind="{
        ...$attrs,
        class: null,
        label: undefined,
        variant: 'outlined',
        id: elementId,
      }"
    >
      <template v-for="(_, name) in $slots" #[name]="slotProps">
        <slot :name="name" v-bind="slotProps || {}" />
      </template>
    </VTextField>
  </div>
</template>