<script setup>
import { requiredValidator } from '@/@core/utils/validators'

const props = defineProps({
  formData: {
    type: Object,
    required: true,
  },
})

const emit = defineEmits(['update:formData'])

// const organizationTypes = ref(["clinic", "pharmacy", "diagnostics", "grooming", "store"])

const recivedServices = ref([])

const serviceOptionsForUI = ref([
])

const stateList = [
  "Andhra Pradesh",
  "Arunachal Pradesh",
  "Assam",
  "Bihar",
  "Chattisgarh",
  "Goa",
  "Gujarat",
  "Haryana",
  "Himachal Pradesh",
  "Jharkhand",
  "Karnataka",
  "Kerala",
  "Madhya Pradesh",
  "Maharashtra",
  "Manipur",
  "Meghalaya",
  "Mizoram",
  "Nagaland",
  "Odisha",
  "Punjab",
  "Rajasthan",
  "Sikkim",
  "Tamil Nadu",
  "Telangana",
  "Tripura",
  "Uttar Pradesh",
  "Uttarakhand",
  "West Bengal",
]

const loading = ref(true)
const formData = ref(props.formData)

recivedServices.value = formData.value.serviceOptions

recivedServices.value.forEach(service => {

  const data = {
    title: `${service.name}`.toUpperCase(),
    value: `${service.id}`,
  }

  serviceOptionsForUI.value.push(data)
})

// for(let i;i < recivedServices.value.length ;i++){}

watch(formData, () => {
  emit('update:formData', formData.value)
})
</script>

<template>
  <section>
    <VRow>
      <VForm>
        <VRow>
          <!-- 👉 Oraganization Name -->
          <VCol cols="12" md="6">
            <AppTextField v-model="formData.organization_name" label="Organization Name" placeholder="Ibridge"
              :rules="[requiredValidator]" />
          </VCol>

          <!-- 👉 Official Email/Oragnization's Email -->
          <VCol cols="12" md="6">
            <AppTextField v-model="formData.organizationEmail" label="Email" placeholder="Email"
              :rules="[emailValidator, requiredValidator]" />
          </VCol>

          <!-- 👉 Official veterinary_licence_info -->
          <VCol cols="12">
            <AppTextField v-model="formData.veterinary_licence_info" label="Veterinary Licence Number"
              placeholder="Veterinary Licence Number" :rules="[requiredValidator]" />
          </VCol>

          <!--
            <VCol
            cols="12"
            md="6"
            >
            <VSelect
            v-model="formData.services"
            :items="serviceOptions"
            label="Services"
            placeholder="Services"
            :rules="[requiredValidator]"
            multiple
            chips
            />
            </VCol> 
          -->

          <!-- 👉 Oraganization Type -->
          <VCol cols="12">
            <VSelect v-model="formData.services" :items="serviceOptionsForUI" placeholder="Select services you provide"
              label="Select services you provide" :rules="[requiredValidator]" multiple chips />
          </VCol>

          <!-- 👉 Registration Documents -->
          <VCol cols="12">
            <VFileInput v-model="formData.business_registration_documents" :loading="loading" color="primary"
              label="Business Registration Documents" :rules="[requiredValidator]" />
          </VCol>

          <!-- 👉 additional_or_training_certificates Documents -->
          <VCol cols="12">
            <VFileInput v-model="formData.additional_or_training_certificates" :loading="loading" color="primary"
              label="Business Registration Documents" :rules="[requiredValidator]" />
          </VCol>

          <!-- 👉 Organization Address -->
          <VCol cols="12">
            <AppTextarea v-model="formData.address" label="Address" rows="3" :rules="[requiredValidator]" />
          </VCol>

          <!-- 👉 Landmark -->
          <VCol cols="12" md="6">
            <AppTextField v-model="formData.locationUrl" label="Location URL" :rules="[requiredValidator]" />
          </VCol>

          <!-- 👉 Landmark -->
          <VCol cols="12" md="6">
            <AppTextField v-model="formData.landmark" label="Landmark" placeholder="Landmark"
              :rules="[requiredValidator]" />
          </VCol>

          <!-- 👉 City -->
          <VCol cols="12" md="6">
            <AppTextField v-model="formData.city" label="City" placeholder="City" :rules="[requiredValidator]" />
          </VCol>

          <!-- 👉 Pincode -->
          <VCol cols="12" md="6">
            <AppTextField v-model="formData.pincode" label="Pincode" placeholder="Pincode"
              :rules="[requiredValidator]" />
          </VCol>

          <!-- 👉 State -->
          <VCol cols="12">
            <AppSelect v-model="formData.state" :items="stateList" label="State" :rules="[requiredValidator]" />
          </VCol>

          <!-- 👉 Remember me -->
          <!--
            <VCol cols="12">
            <VCheckbox
            v-model="checkbox"
            label="Remember me"
            />
            </VCol>

            <VCol
            cols="12"
            class="d-flex gap-4"
            >
            <VBtn type="submit">
            Submit
            </VBtn>

            <VBtn
            type="reset"
            color="secondary"
            variant="tonal"
            >
            Reset
            </VBtn>
            </VCol> 
          -->
        </VRow>
      </VForm>
    </VRow>
  </section>
</template>

<!--
  <template>
  <VRow>
  <VForm @submit.prevent="() => {}">
  <VRow>
  <VCol cols="12">
  <AppTextField 
  v-model="formData.organization_name"
  label="Organization Name"
  placeholder=""
  :rules="[requiredValidator]"
  />
  </VCol>
  
  {/* <VCol cols="12">
  <VSelect
  v-model="formData.organization_type"
  :items="organizationTypes"
  label="Organization Type"
  :rules="[requiredValidator]"
  placeholder="Select organization type"
  />
  </VCol> */}

  <VCol cols="12">
  <VFileInput
  v-model="formData.business_registration_documents"
  :loading="loading"
  color="primary"
  label="Business Registration Documents"
  />
  </VCol>
  
  <VCol cols="12">
  <AppTextarea
  v-model="formData.address"
  label="Address"
  rows="3"
  />
  </VCol>
  <VCol
  cols="12"
  md="6"
  >
  <AppTextField
  v-model="formData.pincode"
  label="Pincode"
  type="number"
  />
  </VCol>
  
      
  <VCol
  cols="12"
  md="6"
  >
  <AppTextField
  v-model="formData.landmark"
  label="Landmark"
  />
  </VCol>
  
  <VCol
  cols="12"
  md="6"
  >
  <AppTextField 
  v-model="formData.city"
  label="City" 
  />
  </VCol>
  
  <VCol
  cols="12"
  md="6"
  >
  <AppSelect
  v-model="formData.state"
  :items="stateList"
  label="State"
  />
  </VCol>
  </VRow>
  </VForm>
  </VRow>
  </template> 
-->
