<script setup>
import { fetchAllServiceProviders } from '@/apiServices/serviceProviers'
import axios from '@axios'
import avatar1 from '@images/avatars/avatar-14.png'
import {
  emailValidator,
  requiredValidator,
} from '@validators'
import { watch } from 'vue'
import { useRoute } from 'vue-router'
import { PerfectScrollbar } from 'vue3-perfect-scrollbar'


const options = ref({
  page: 1,
  itemsPerPage: 10,
  sortBy: [],
  groupBy: [],
  search: undefined,
})

const props = defineProps({
  isDrawerOpen: {
    type: Boolean,
    required: true,
  },
  userData: {
    required: false,
    type: String
  },

})

const emit = defineEmits([
  'update:isDrawerOpen',
  'userData',
])


const route = useRoute()
const isFormValid = ref(false)
const refForm = ref()
const fullName = ref(props.userData ? props.userData.fullname : '')
const email = ref(props.userData ? props.userData.email : '')
const contact = ref(props.userData ? props.userData.contact : '')
const user_role = ref(props.userData ? props.userData.user_role : '')
const services = ref([]);
const status = ref(props.userData ? props.userData.status : '')
const userData = ref('')
const snacMsg = ref('')
const isSnackbarVisible = ref(false)
const snackbarColor = ref('success')
const isUpdate = ref(false)
const avatarImg = ref(avatar1)
const choosenAvatar = ref(props.userData ? props.userData.avatar : '')
const is_superadmin_registration = ref(true)
const companyRadio = ref(false)
const individualRadio = ref(false)

watch(user_role, (newValue, oldValue) => {
  if (newValue === 'Individual') {
    individualRadio.value = true;
    companyRadio.value = false;
  } else if (newValue === 'Company') {
    individualRadio.value = false;
    companyRadio.value = true;
  } else {
    individualRadio.value = false;
    companyRadio.value = false;
  }
})

const changeAvatar = file => {
  const fileReader = new FileReader()
  const { files } = file.target
  if (files && files.length) {
    choosenAvatar.value = files[0];

    fileReader.readAsDataURL(files[0])
    fileReader.onload = () => {
      if (typeof fileReader.result === 'string')
        avatarImg.value = fileReader.result
    }
  }
}

// reset avatar image
const resetAvatar = () => {
  avatarImg.value = '';
}

const checkEdit = () => {
  if (props.userData != null) {
    isUpdate.value = true;
  }
}

checkEdit();

userData.value = JSON.parse(localStorage.getItem('userData'))

// 👉 drawer close
const closeNavigationDrawer = () => {
  emit('update:isDrawerOpen', false)
  nextTick(() => {
    refForm.value?.reset()
    refForm.value?.resetValidation()
  })
}

const handleResponseError = (error) => {
  console.error(error)
  const status = error.response?.data?.status
  snacMsg.value = error.response?.data?.error || 'An error occurred'
  isSnackbarVisible.value = true
  snackbarColor.value = 'error'
}

const handleResponseSuccess = (response) => {
  // Extract the success message from the response if available
  const successMessage = response.data?.message || 'Operation completed successfully.';

  // Update the snackbar message with the success message
  snacMsg.value = successMessage;
  isSnackbarVisible.value = true;  // Show the snackbar
  snackbarColor.value = 'success';  // Set the snackbar to display success styling
}

const onSubmit = () => {
  refForm.value?.validate().then(async ({ valid }) => {
    if (valid) {
      emit('userData', {
        // id: 0,
        fullName: fullName.value,
        // company: company.value,
        // role_id: role.value,
        user_role: user_role.value,
        // country: country.value,
        contact: contact.value,
        email: email.value,
        
        // currentPlan: plan.value,
        status: status.value,
        // avatar: avatarImg.value,
        billing: 'Auto Debit',
        is_superadmin_registration: is_superadmin_registration.value
      })

      try {
        if (!isUpdate.value) {
          let count = 0;
          const response = await axios.post(`/api/auth/ServiceProvider/register/`, {
            fullName: fullName.value,
            email: email.value,
            contact: contact.value,
            // service_ids: services.value,
            user_role: user_role.value,
            status: status.value,
            is_superadmin_registration: is_superadmin_registration.value
          });
          if (response.status == 201 || response.status == 200) {
            handleResponseSuccess(response)
            await fetchAllServiceProviders()
            closeNavigationDrawer()
          }
        } else {
          await updateOnSubmit()
        }
      } catch (error) {
        handleResponseError(error)
      }
    }
  })
}

watch(services, (newValue) => {
  if (newValue) {
    return newValue
  }
})

const updateOnSubmit = async () => {
  try {
    const response = await axios.post(`/api/auth/ServiceProvider/updateSubuser/`, {
      contact: contact.value,
      email: email.value,
      fullname: fullName.value,
      user_role: user_role.value,
      status: status.value,
      is_superadmin_registration: is_superadmin_registration.value
    })
    if (response.status === 200) {
      handleResponseSuccess(response)
      isUpdate.value = false
      await fetchAllServiceProviders()
      closeNavigationDrawer()
    }
  } catch (error) {
    handleResponseError(error)
    console.log(error);
  }
}

const handleDrawerModelValueUpdate = val => {
  emit('update:isDrawerOpen', val)
}
</script>

<template>
  <VNavigationDrawer persistent :width="400" location="end" class="scrollable-content" :model-value="props.isDrawerOpen"
    @update:model-value="handleDrawerModelValueUpdate">
    <!-- 👉 Title -->
    <AppDrawe-rHeaderSection title="Add User" @cancel="closeNavigationDrawer" />

    <PerfectScrollbar :options="{ wheelPropagation: false }">
      <VCard flat>
        <VCardText>
          <!-- <VCardText class="d-flex">
            <VAvatar rounded size="100" class="me-6" :image="avatarImg" />
            <form class="d-flex flex-column justify-center gap-4">
              <div class="d-flex flex-wrap gap-2">
                <VBtn color="primary" @click="refInputEl?.click()">
                  <VIcon icon="tabler-cloud-upload" class="d-sm-none" />
                  <span class="d-none d-sm-block">Upload new photo</span>
                </VBtn>

                <input ref="refInputEl" type="file" name="file" accept=".jpeg,.png,.jpg,GIF" hidden
                  @input="changeAvatar">

                <VBtn type="reset" color="secondary" variant="tonal" @click="resetAvatar">
                  <span class="d-none d-sm-block">Reset</span>
                  <VIcon icon="tabler-refresh" class="d-sm-none" />
                </VBtn>
              </div>

              <p class="text-body-1 mb-0">
                Allowed JPG, GIF or PNG. Max size of 800K
              </p>
            </form>
          </VCardText> -->
          <!-- 👉 Form -->
          <VForm ref="refForm" v-model="isFormValid" @submit.prevent="onSubmit">
            <VRow>
              <!-- 👉 Full name -->
              <VCol cols="12">
                <AppTextField v-model="fullName" :rules="[requiredValidator]" label="Full Name" />
              </VCol>

              <!-- 👉 Email -->
              <VCol cols="12">
                <AppTextField v-model="email" :rules="[requiredValidator, emailValidator]" label="Email" />
              </VCol>

              <!-- 👉 Contact -->
              <VCol cols="12">
                <AppTextField v-model="contact" :rules="[requiredValidator]" label="Contact" :maxlength="10" />
              </VCol>

              <VCol cols="12" class="d-flex align-center text-primary">
                <VRadioGroup v-model="user_role" inline>
                  <VRadio label="Individual" value="individual" density="compact" />
                  <VRadio label="Company" value="company" density="compact" />
                </VRadioGroup>
              </VCol>

              <!-- 👉 Status -->
              <VCol cols="12">
                <AppSelect v-model="status" label="Select Status" :rules="[requiredValidator]"
                  :items="[{ title: 'Active', value: 'active' }, { title: 'Inactive', value: 'inactive' }, { title: 'Pending', value: 'pending' }]" />
              </VCol>

              <!-- 👉 Submit and Cancel -->
              <!-- 👉 Sticky Footer -->
    <div class="pa-4 d-flex justify-end gap-2 " style="z-index: 1; background-color: white;">
      <VBtn type="reset" variant="tonal" color="secondary" @click="closeNavigationDrawer">
        Cancel
      </VBtn>
      <VBtn type="submit" color="primary" @click="onSubmit">
        {{ isUpdate ? 'Update' : 'Submit' }}
      </VBtn>
    </div>
              <VSnackbar v-model="isSnackbarVisible" timeout="3000" :color="snackbarColor">
                <div class="text-center">
                  {{ snacMsg }}
                </div>
              </VSnackbar>
            </VRow>
          </VForm>
        </VCardText>
      </VCard>
    </PerfectScrollbar>
  </VNavigationDrawer>
</template>
