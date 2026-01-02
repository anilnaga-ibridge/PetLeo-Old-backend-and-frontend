<script setup>
import { emailValidator, requiredValidator } from '@/@core/utils/validators'
import axios from '@axios'
import avatar1 from '@images/avatars/avatar-14.png'

const refForm = ref()
const isSnackbarVisible = ref(false)
const snacMsg = ref('')
const snackbarColor = ref('success')

const accountData = ref(
  {
    avatarImg: avatar1,
    name: '',
    email: '',
    contact: '',
    address: '',
    gender: '',
    age: '',
    state: '',
    zipcode: '',
    country: '',
    language: '',
  },

)

const userData = JSON.parse(localStorage.getItem('userData'))

const fetchUser = () => {
  axios.get(`/api/auth/UserApp/fetchUser/?id=${userData.id}`, {
  }).then(r => {
    if (r.status == 200) {
      accountData.value.email = r.data.user_data.email
      accountData.value.name = r.data.user_data.name

      // accountData.value.first_name=r.data.user_data.first_name
      // accountData.value.last_name=r.data.user_data.last_name
      accountData.value.contact = r.data.user_data.contact

      // accountData.value.country=r.data.user_data.country
      accountData.value.address = r.data.user_data.address
      accountData.value.gender = r.data.user_data.gender
      accountData.value.age = r.data.user_data.age

      // accountData.value.language=r.data.user_data.language
    }

    return null
  }).catch(e => {

    console.error(e)

  })
}

fetchUser()

const onFormSubmit = async () => {

  const user_Data = JSON.parse(localStorage.getItem('userData'))
  const pk = user_Data.id

  refForm.value?.validate().then(async ({ valid: isValid }) => {
    if (isValid)

      try {
        const response = await axios.put(`/api/auth/UserApp/updateUser/${pk}/`, {
          name: accountData.value.name,
          email: accountData.value.name,

          // first_name: accountData.value.first_name,
          // last_name: accountData.value.last_name,
          contact: accountData.value.contact,
          address: accountData.value.address,

          gender: accountData.value.gender,
          age: accountData.value.age,

          // country: accountData.value.country,
          // language: accountData.value.language,
        })

        if (response.status == 200) {
          snacMsg.value = `User details Updated successfully.`
          isSnackbarVisible.value = true

          const updatedUserData = { ...userData, ...accountData.value }

          localStorage.setItem('userData', JSON.stringify(updatedUserData))
        }

        // emit('update:isDialogVisible', false)

        // emit('submit', userData.value)
      } catch (e) {
        console.error(e)
        snacMsg.value = 'Error Updating the User details! please try again'
        isSnackbarVisible.value = true
      }
  })



}

const refInputEl = ref()
const isConfirmDialogOpen = ref(false)
const accountDataLocal = ref(accountData.value)
const isAccountDeactivated = ref(false)
const validateAccountDeactivation = [v => !!v || 'Please confirm account deactivation']

const resetForm = () => {
  accountDataLocal.value = accountData.value
}

const changeAvatar = file => {
  const fileReader = new FileReader()
  const { files } = file.target
  if (files && files.length) {
    fileReader.readAsDataURL(files[0])
    fileReader.onload = () => {
      if (typeof fileReader.result === 'string')
        accountDataLocal.value.avatarImg = fileReader.result
    }
  }
}

// reset avatar image
const resetAvatar = () => {
  accountDataLocal.value.avatarImg = accountData.value.avatarImg
}

const timezones = [
  '(GMT-11:00) International Date Line West',
  '(GMT-11:00) Midway Island',
  '(GMT-10:00) Hawaii',
  '(GMT-09:00) Alaska',
  '(GMT-08:00) Pacific Time (US & Canada)',
  '(GMT-08:00) Tijuana',
  '(GMT-07:00) Arizona',
  '(GMT-07:00) Chihuahua',
  '(GMT-07:00) La Paz',
  '(GMT-07:00) Mazatlan',
  '(GMT-07:00) Mountain Time (US & Canada)',
  '(GMT-06:00) Central America',
  '(GMT-06:00) Central Time (US & Canada)',
  '(GMT-06:00) Guadalajara',
  '(GMT-06:00) Mexico City',
  '(GMT-06:00) Monterrey',
  '(GMT-06:00) Saskatchewan',
  '(GMT-05:00) Bogota',
  '(GMT-05:00) Eastern Time (US & Canada)',
  '(GMT-05:00) Indiana (East)',
  '(GMT-05:00) Lima',
  '(GMT-05:00) Quito',
  '(GMT-04:00) Atlantic Time (Canada)',
  '(GMT-04:00) Caracas',
  '(GMT-04:00) La Paz',
  '(GMT-04:00) Santiago',
  '(GMT-03:30) Newfoundland',
  '(GMT-03:00) Brasilia',
  '(GMT-03:00) Buenos Aires',
  '(GMT-03:00) Georgetown',
  '(GMT-03:00) Greenland',
  '(GMT-02:00) Mid-Atlantic',
  '(GMT-01:00) Azores',
  '(GMT-01:00) Cape Verde Is.',
  '(GMT+00:00) Casablanca',
  '(GMT+00:00) Dublin',
  '(GMT+00:00) Edinburgh',
  '(GMT+00:00) Lisbon',
  '(GMT+00:00) London',
]

const currencies = [
  'USD',
  'EUR',
  'GBP',
  'AUD',
  'BRL',
  'CAD',
  'CNY',
  'CZK',
  'DKK',
  'HKD',
  'HUF',
  'INR',
]
</script>

<template>
  <VRow>
    <VCol cols="12">
      <VCard title="Profile Details">
        <VCardText class="d-flex">
          <!-- 👉 Avatar -->
          <VAvatar rounded size="100" class="me-6" :image="accountDataLocal.avatarImg" />

          <!-- 👉 Upload Photo -->
          <form class="d-flex flex-column justify-center gap-4">
            <div class="d-flex flex-wrap gap-2">
              <VBtn color="primary" @click="refInputEl?.click()">
                <VIcon icon="tabler-cloud-upload" class="d-sm-none" />
                <span class="d-none d-sm-block">Upload new photo</span>
              </VBtn>

              <input ref="refInputEl" type="file" name="file" accept=".jpeg,.png,.jpg,GIF" hidden @input="changeAvatar">

              <VBtn type="reset" color="secondary" variant="tonal" @click="resetAvatar">
                <span class="d-none d-sm-block">Reset</span>
                <VIcon icon="tabler-refresh" class="d-sm-none" />
              </VBtn>
            </div>

            <p class="text-body-1 mb-0">
              Allowed JPG, GIF or PNG. Max size of 800K
            </p>
          </form>
        </VCardText>

        <VDivider />

        <VCardText class="pt-2">
          <!-- 👉 Form -->
          <VForm ref="refForm" class="mt-6" @submit.prevent="onFormSubmit">
            <VRow>
              <!-- 👉 First Name -->
              <VCol md="6" cols="12">
                <AppTextField v-model="accountDataLocal.username" label="UserName" :rules="[requiredValidator]" />
              </VCol>

              <VCol md="6" cols="12">
                <AppTextField v-model="accountDataLocal.first_name" label="First Name" :rules="[requiredValidator]" />
              </VCol>

              <!-- 👉 Last Name -->
              <VCol md="6" cols="12">
                <AppTextField v-model="accountDataLocal.last_name" label="Last Name" :rules="[requiredValidator]" />
              </VCol>

              <!-- 👉 Email -->
              <VCol cols="12" md="6">
                <AppTextField v-model="accountDataLocal.email" label="E-mail" type="email"
                  :rules="[emailValidator, requiredValidator]" />
              </VCol>


              <!-- 👉 Phone -->
              <VCol cols="12" md="6">
                <AppTextField v-model="accountDataLocal.contact" label="Phone Number" :rules="[requiredValidator]" />
              </VCol>

              <!-- 👉 Address -->
              <VCol cols="12" md="6">
                <AppTextField v-model="accountDataLocal.address" label="Address" :rules="[requiredValidator]" />
              </VCol>

              <!-- 👉 State -->
              <VCol cols="12" md="6">
                <AppTextField v-model="accountDataLocal.state" label="State" :rules="[requiredValidator]" />
              </VCol>

              <!-- 👉 Zip Code -->
              <VCol cols="12" md="6">
                <AppTextField v-model="accountDataLocal.zipcode" label="Zip Code" :rules="[requiredValidator]" />
              </VCol>

              <!-- 👉 Country -->
              <VCol cols="12" md="6">
                <AppSelect v-model="accountDataLocal.country" label="Country"
                  :items="['USA', 'Canada', 'UK', 'India', 'Australia']" :rules="[requiredValidator]" />
              </VCol>

              <!-- 👉 Language -->
              <VCol cols="12" md="6">
                <AppSelect v-model="accountDataLocal.language" label="Language"
                  :items="['English', 'Spanish', 'Arabic', 'Hindi', 'Urdu']" :rules="[requiredValidator]" />
              </VCol>

              <!-- 👉 Timezone -->
              <!--
                <VCol
                cols="12"
                md="6"
                >
                <AppSelect
                v-model="accountDataLocal.timezone"
                label="Timezone"
                :items="timezones"
                :menu-props="{ maxHeight: 200 }"
                :rules="[requiredValidator ]"
                />
                </VCol> 
              -->

              <!-- 👉 Currency -->
              <!--
                <VCol
                cols="12"
                md="6"
                >
                <AppSelect
                v-model="accountDataLocal.currency"
                label="Currency"
                :items="currencies"
                :menu-props="{ maxHeight: 200 }"
                :rules="[requiredValidator]"
                />
                </VCol> 
              -->

              <!-- 👉 Form Actions -->
              <VCol cols="12" class="d-flex flex-wrap gap-4">
                <VBtn type="submit">
                  Save changes
                </VBtn>

                <VBtn color="secondary" variant="tonal" type="reset" @click.prevent="resetForm">
                  Reset
                </VBtn>
              </VCol>
            </VRow>
          </VForm>
        </VCardText>
      </VCard>
    </VCol>

    <VCol cols="12">
      <!-- 👉 Delete Account -->
      <VCard title="Delete Account">
        <VCardText>
          <!-- 👉 Checkbox and Button  -->
          <div>
            <VCheckbox v-model="isAccountDeactivated" :rules="validateAccountDeactivation"
              label="I confirm my account deactivation" />
          </div>

          <VBtn :disabled="!isAccountDeactivated" color="error" class="mt-3" @click="isConfirmDialogOpen = true">
            Deactivate Account
          </VBtn>
        </VCardText>
      </VCard>
    </VCol>
    <VSnackbar v-model="isSnackbarVisible" timeout="3000" :color="snackbarColor">
      <div class="centre">
        {{ snacMsg }}
      </div>
    </VSnackbar>
  </VRow>

  <!-- Confirm Dialog -->
  <ConfirmDialog v-model:isDialogVisible="isConfirmDialogOpen"
    confirmation-question="Are you sure you want to deactivate your account?" confirm-title="Deactivated!"
    confirm-msg="Your account has been deactivated successfully." cancel-title="Cancelled"
    cancel-msg="Account Deactivation Cancelled!" />
</template>
