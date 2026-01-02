<script setup>
import axios from '@axios'

const props = defineProps({
  userData: {
    type: Object,
    required: false,
    default: () => ({
      id: 0,
      fullName: '',
      firstName: '',
      lastName: '',
      company: '',
      role: '',
      username: '',
      country: '',
      contact: '',
      email: '',
      currentPlan: '',
      status: '',
      avatar: '',
      taskDone: null,
      projectDone: null,
      taxId: '',
      language: '',
      age: '',

    }),
  },
  isDialogVisible: {
    type: Boolean,
    required: true,
  },
})

const emit = defineEmits([
  'submit',
  'update:isDialogVisible',
])


const snacMsg = ref('')
const isSnackbarVisible = ref(false)
const snackbarColor = ref('success')

const userData = ref(structuredClone(toRaw(props.userData)))

// const userData = ref()
const isUseAsBillingAddress = ref(false)

watch(props, () => {
  userData.value = structuredClone(toRaw(props.userData))
})

const onFormSubmit = async () => {
  const user_Data = JSON.parse(localStorage.getItem('userData'))
  const pk = user_Data.id
  try {
    const response = await axios.post(`/api/auth/ServiceProvider/updateMainUser/?id=${pk}`, {

      fullName: userData.value.fullName,
      email: userData.value.email,
      contact: userData.value.contact,
      address: userData.value.address,
      status: userData.value.status,
    })
    if (response.status == 200) {
      snacMsg.value = `User details Updated successfully.`
      snackbarColor.value = 'success'
      isSnackbarVisible.value = true
    }

    emit('update:isDialogVisible', false)

    emit('submit', userData.value)
  } catch (e) {
    console.error(e)
    snacMsg.value = 'Error updating the user details! please try again'
    snackbarColor.value = 'error'
    isSnackbarVisible.value = true
  }

}

const onFormReset = () => {
  userData.value = structuredClone(toRaw(props.userData))
  emit('update:isDialogVisible', false)
}

const dialogModelValueUpdate = val => {
  emit('update:isDialogVisible', val)
}
</script>

<template>
  <VDialog :width="$vuetify.display.smAndDown ? 'auto' : 677" :model-value="props.isDialogVisible"
    @update:model-value="dialogModelValueUpdate">
    <!-- Dialog close btn -->
    <DialogCloseBtn @click="dialogModelValueUpdate(false)" />

    <VCard class="pa-sm-8 pa-5">
      <VCardItem class="text-center">
        <VCardTitle class="text-h5 mb-3">
          Edit User Information
        </VCardTitle>
        <p class="mb-0">
          Updating user details will receive a privacy audit.
        </p>
      </VCardItem>

      <VCardText>
        <!-- 👉 Form -->
        <VForm class="mt-6" @submit.prevent="onFormSubmit">
          <VRow>
            <!-- 👉 Name -->
            <VCol cols="12" md="6">
              <AppTextField v-model="userData.fullName" label="Name" />
            </VCol>

            <!-- 👉 Role -->
            <VCol cols="12" md="6">
              <AppTextField :disabled="!!userData.user_role" v-model="userData.user_role" label="Role" />
            </VCol>

            <!-- 👉 Billing Email -->
            <VCol cols="12" md="6">
              <AppTextField :disabled="!!userData.email" v-model="userData.email" label="Email" />
            </VCol>

            <!-- 👉 Status -->
            <VCol cols="12" md="6">
              <AppTextField :disabled="!!userData.status" v-model="userData.status" label="Status" />
            </VCol>

            <!-- 👉 Contact -->
            <VCol cols="12" md="6">
              <AppTextField :disabled="!!userData.contact" v-model="userData.contact" label="Contact" />
            </VCol>

            <!-- 👉 Address -->
            <VCol cols="12" md="6">
              <AppTextField v-model="userData.address" chips multiple label="Address" />
            </VCol>

            <!-- 👉 Submit and Cancel -->
            <VCol cols="12" class="d-flex flex-wrap justify-center gap-4">
              <VBtn type="submit">
                Submit
              </VBtn>

              <VBtn color="secondary" variant="tonal" @click="onFormReset">
                Cancel
              </VBtn>
            </VCol>
          </VRow>
        </VForm>
      </VCardText>
    </VCard>
  </VDialog>
  <VSnackbar v-model="isSnackbarVisible" timeout="3000" :color="snackbarColor">
    <div class="text-center">
      {{ snacMsg }}
    </div>
  </VSnackbar>
</template>

<style>
.v-radio-group .v-row {
  flex-wrap: nowrap;
}
</style>