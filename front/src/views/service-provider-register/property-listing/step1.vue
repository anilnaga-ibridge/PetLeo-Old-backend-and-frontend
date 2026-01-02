<script setup>
import {
  emailValidator,
  mobileNumberValidator,
  requiredValidator,
} from '@validators'

const props = defineProps({
  formData: {
    type: Object,
    required: true,
  },
})

const emit = defineEmits(['update:formData'])

const formData = ref(props.formData)

watch(formData, () => {
  emit('update:formData', formData.value)
})
</script>

<template>
  <section>
    <VRow>
      <VCol cols="12">
        <AppTextField
          v-model="formData.fullName"
          label="Full Name"
          placeholder="John Doe"
          :rules="[requiredValidator]"
        />
      </VCol>
      <VCol cols="12">
        <AppTextField
          v-model="formData.email"
          label="Email"
          placeholder="example@gmail.com"
          :rules="[requiredValidator, emailValidator]"
        />
      </VCol>
      <VCol cols="12">
        <AppTextField
          v-model="formData.contact"
          label="Contact"
          :rules="[requiredValidator,mobileNumberValidator]"
        />
      <!-- <span>+91</span> -->
      </VCol>
      <VCol cols="12">
        <AppTextField
          v-model="formData.age"
          label="age"
          placeholder=""
          :rules="[requiredValidator]"
        />
      </VCol>

      <VCol cols="12">
        <VRow no-gutters>
          <VCol
            cols="12"
            md="3"
            class="d-flex align-items-center"
          >
            <label
              class="v-label text-body-2 text-high-emphasis"
              for="genderHorizontalIcons"
            >Gender (Optional)</label>
          </VCol>

          <VCol
            cols="12"
            md="9"
          >
            <VRow>
              <VCol cols="4">
                <VCheckbox
                  v-model="formData.gender"
                  value="male"
                  label="Male"
                  prepend-inner-icon="tabler-male"
                />
              </VCol>
              <VCol cols="4">
                <VCheckbox
                  v-model="formData.gender"
                  value="female"
                  label="Female"
                  prepend-inner-icon="tabler-female"
                />
              </VCol>
              <VCol cols="4">
                <VCheckbox
                  v-model="formData.gender"
                  value="other"
                  label="Other"
                  prepend-inner-icon="tabler-transgender"
                />
              </VCol>
            </VRow>
          </VCol>
        </VRow>
      </VCol>
    </VRow>
  </section>
</template>

<style lang="scss">
.span {
  margin-top: 1px;
  padding-top: 1px
}
</style>
