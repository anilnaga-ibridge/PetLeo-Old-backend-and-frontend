<script setup>
const props = defineProps({
  icon: {
    type: String,
    required: false,
    default: 'tabler-x',
  },
  iconSize: {
    type: String,
    required: false,
    default: '22',
  },
  color: {
    type: String,
    required: false,
    default: 'primary',
  },
})
</script>

<template>
  <IconBtn
    variant="elevated"
    class="v-dialog-close-btn"
  >
    <VIcon
      :color="props.color"
      :icon="props.icon"
      :size="props.iconSize"
    />
  </IconBtn>
</template>
