<script setup>
const props = defineProps({
  title: {
    type: String,
    required: true,
  },
  showDelete: {
    type: Boolean,
    default: false,
  },
})

const emit = defineEmits(['cancel', 'delete'])
</script>

<template>
  <div class="px-5 py-3 d-flex align-center">
    <h3 class="font-weight-medium text-xl">
      {{ props.title }}
    </h3>
    <VSpacer />

    <slot name="beforeClose" />

    <IconBtn v-if="props.showDelete" @click="$emit('delete')">
      <VIcon
        size="18"
        icon="tabler-trash-x-filled"
        style="color: red !important"
      />
    </IconBtn>

    <IconBtn @click="$emit('cancel')">
      <VIcon
        size="18"
        icon="tabler-x"
      />
    </IconBtn>
  </div>
</template>
