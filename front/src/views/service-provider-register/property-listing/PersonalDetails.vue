<script setup>
const props = defineProps({
  formData: {
    type: null,
    required: true,
  },
})

const emit = defineEmits(['update:formData'])

const propertyRadioContent = [
  {
    title: 'I am the builder',
    desc: 'List property as Builder, list your project and get highest reach fast.',
    icon: {
      icon: 'custom-office',
      size: '40',
    },
    value: 'builder',
  },
  {
    title: 'I am the owner',
    desc: 'Submit property as an Individual. Lease, Rent or Sell at the best price.',
    icon: {
      icon: 'custom-diamond',
      size: '40',
    },
    value: 'owner',
  },
  {
    title: 'I am the broker',
    desc: 'Earn highest commission by listing your clients properties at best price.',
    value: 'broker',
    icon: {
      icon: 'custom-suitcase',
      size: '40',
    },
  },
]

const formData = ref(props.formData)

watch(formData, () => {
  emit('update:formData', formData.value)
})
</script>

<template>
  <VForm>
    <VRow>
      <!--
        <VCol cols="12">
        <CustomRadiosWithIcon
        v-model:selected-radio="formData.userType"
        :radio-content="propertyRadioContent"
        :grid-column="{ cols: '12', sm: '4' }"
        />
        </VCol> 
      -->

      <VCol cols="12">
        <!-- 👉 First Name -->
        <AppTextField
          v-model="formData.fullName"
          label="First Name"
          placeholder="John Doe"
        />
      </VCol>

      <VCol cols="12">
        <!-- 👉 Last Name -->
        <AppTextField
          v-model="formData.email"
          label="Email"
          placeholder="john@gmail.com"
        />
      </VCol>

      <VCol cols="12">
        <!-- 👉 Username -->
        <AppTextField
          v-model="formData.contact"
          label="Contact"
          placeholder=""
        />
      </VCol>
    </VRow>
  </VForm>
</template>
