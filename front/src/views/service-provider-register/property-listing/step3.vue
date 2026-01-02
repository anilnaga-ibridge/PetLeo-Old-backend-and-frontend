<script setup>
const props = defineProps({
  formData: {
    type: null,
    required: true,
  },
})

const emit = defineEmits(['updates:formData'])


const loading = ref(true)
const formData = ref(props.formData)

watch(formData, () => {
  emit('update:formData', formData.value)
})

watch(formData.value, () => {
  loading.value = !formData.value.id_card_front[0]
})
</script>

<template>
  <section>
    <Vrow>
      <VFileInput
        v-model="formData.id_card_front"
        :loading="loading"
        color="primary"
        label="Id card front"
        class="mb-3"
      />

      <VFileInput
        v-model="formData.id_card_back"
        class="mt-3 mb-3"
        :loading="loading"
        color="primary"
        label="Id card back"
      />
    </Vrow>
  </section>
</template>
