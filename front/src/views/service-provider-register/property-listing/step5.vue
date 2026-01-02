<script setup>
const props = defineProps({
  formData: {
    type: Object,
    required: true,
  },
})

const emit = defineEmits(['update:formData'])

const loading = ref(true)
const formData = ref(props.formData)

watch(formData, () => {
  emit('update:formData', formData.value)
})
</script>

<template>
  <section>
    <!-- <VRow v-model="panel"> -->
    <!-- SECTION Delivery Address -->
    <VRow>
      <VForm @submit.prevent="() => {}">
        <VRow>
          <!-- 👉 Organization Name -->
          <VCol cols="12">
            <AppTextField 
              v-model="formData.password"
              label="Set Password for Your Account!"
              type="password"
              placeholder=""
              :rules="[requiredValidator]"
            />
          </VCol>
        </VRow>
      </VForm>
    </VRow>

    <!-- !SECTION Delivery Address -->
  </section>
</template>
  
  <style lang="scss">
  .delivery-options {
    .v-selection-control-group {
      inline-size: 100%;
    }
  }
  
  .delivery-option {
    padding: 1rem;
    border: 1px solid rgba(var(--v-border-color), var(--v-border-opacity));
  
    &.active {
      border-color: rgb(var(--v-theme-primary));
    }
  }
  </style>