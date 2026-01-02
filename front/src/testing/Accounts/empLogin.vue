<script setup>
import { useAppAbility } from '@/plugins/casl/useAppAbility'
import axios from '@axios'
import { useGenerateImageVariant } from '@core/composable/useGenerateImageVariant'
import authV2MaskDark from '@images/pages/misc-mask-dark.png'
import authV2MaskLight from '@images/pages/misc-mask-light.png'
import {
  mobileNumberValidator,
  requiredValidator
} from '@validators'
import { VForm } from 'vuetify/components/VForm'
import appConfig from '@/services/appConfig'
import casual from '/src/assets/petlioImages/casual-life-3d-female-veterinarian-with-dog.png'
import logo from '@/assets/petlioImages/gptlogo.png'

const authThemeMask = useGenerateImageVariant(authV2MaskLight, authV2MaskDark)
const route = useRoute()
const router = useRouter()
const ability = useAppAbility()

const refVForm = ref()
const isSnackbarVisible = ref(false)
const snacMsg = ref('')
const snackbarColor = ref('success')
const email = ref('')
const password = ref('')
const isPasswordVisible = ref(false)
const isConfirmPasswordVisible = ref(false)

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

const login = async () => {
  await axios.post('/api/auth/accounts/employee/login/', {
    email: email.value,
    password: password.value,
  }).then(r => {
    if (r.status == 201) {
      snacMsg.value = `Please check your mobile, an OTP has been sent to ${contact.value}`
      snackbarColor.value = 'success'
      isSnackbarVisible.value = true

      const { user_data, userAbilities } = r.data

      //below arrange values for load services options
      appConfig.user_role = userData && userData.user_role ? userData.user_role : null;
      appConfig.accessibleServices = userData && userData.role ? userData.role : null;

      localStorage.setItem('userData', JSON.stringify(user_data))
      localStorage.setItem('userAbilities', JSON.stringify(userAbilities))
      ability.update(userAbilities)

      setTimeout(() => {
        router.push({ name: 'empDashboard' })
      }, 2000)

      setTimeout(() => {
        // router.push({ name: 'verify-email-v2' })
        router.replace(route.query.to ? String(route.query.to) : '/')

      }, 2000)

    } else if (r.status == 200) {
      const { user_data, userAbilities } = r.data


      localStorage.setItem('userData', JSON.stringify(user_data))
      localStorage.setItem('userAbilities', JSON.stringify(userAbilities))

      ability.update(userAbilities)

      handleResponseSuccess(r)

      setTimeout(() => {
        router.push({ name: 'empDashboard' })
      }, 2000)
    }

    return null
  }).catch(e => {
    console.error(e)
    handleResponseError(e)
    // if (e.response.status == 400) {
    //   snacMsg.value = `User Does not exists! Please Proceed to register.`
    //   snackbarColor.value = 'error'
    //   isSnackbarVisible.value = true
    // } else {
    //   snacMsg.value = `Error sending the OTP! please try again`
    //   snackbarColor.value = 'error'
    //   isSnackbarVisible.value = true
    // }
  })
}

const onSubmit = async () => {
  refVForm.value?.validate().then(async ({ valid: isValid }) => {
    if (isValid)
      await login()
  })
}
</script>

<template>
  <div class="d-flex justify-center flex-wrap gap-3">
    <VRow no-gutters class="auth-wrapper bg-surface">
      <VCol lg="8" class="d-none d-lg-flex">
        <div class="position-relative bg-background rounded-lg w-100 ma-8 me-0">
          <div class="d-flex align-center justify-center w-100 h-100">
            <VImg max-width="505" :src="casual" class="auth-illustration mt-16 mb-2" />
          </div>
          <VImg :src="authThemeMask" class="auth-footer-mask" />
        </div>
      </VCol>

      <VCol cols="12" lg="4" class="auth-card-v2 d-flex align-center justify-center">
        <VCard flat :max-width="500" class="mt-12 mt-sm-0 pa-4">
          <VCardText>
            <VImg :src="logo" class="mb-6" style="height: 130px;" />

            <h5 class="text-h5 mb-1">
              Welcome to <span class="text-capitalize">Pet Planet</span>! 👋🏻
            </h5>
            <p class="mb-0">
              Please sign-in to your account and start the adventure
            </p>
          </VCardText>

          <VCardText>
            <VForm ref="refVForm" @submit.prevent="onSubmit">
              <VRow>
                <!-- Phone Number -->
                <VCol cols-12 class="d-flex align-center text-primary">
                  <AppTextField v-model="email" label="Email" autofocus
                    :rules="[requiredValidator, alphaDashValidator, mobileNumberValidator]" :maxlength="10" />
                </VCol>
                <VCol cols="12">
                <AppTextField
                  v-model="password"
                  autofocus
                  label="New Password"
                  :type="isPasswordVisible ? 'text' : 'password'"
                  :append-inner-icon="isPasswordVisible ? 'tabler-eye-off' : 'tabler-eye'"
                  @click:append-inner="isPasswordVisible = !isPasswordVisible"
                />
              </VCol>

              <!-- Confirm Password -->
              <!-- <VCol cols="12">
                <AppTextField
                  v-model="form.confirmPassword"
                  label="Confirm Password"
                  :type="isConfirmPasswordVisible ? 'text' : 'password'"
                  :append-inner-icon="isConfirmPasswordVisible ? 'tabler-eye-off' : 'tabler-eye'"
                  @click:append-inner="isConfirmPasswordVisible = !isConfirmPasswordVisible"
                />
              </VCol> -->

                <VCol cols="12" class="text-center">
                  <VBtn block type="submit">
                    Login
                  </VBtn>
                </VCol>

                <!-- create account -->
                <VCol cols="12" class="text-center">
                  <span>New on our platform?</span>
                  <RouterLink class="text-primary ms-2" :to="{ name: 'serviceProvider-register' }">
                    Create an account
                  </RouterLink>
                </VCol>

                <!-- auth providers -->
                <VCol cols="12" class="text-center">
                  <AuthProvider />
                </VCol>
              </VRow>
            </VForm>
          </VCardText>
        </VCard>
      </VCol>
    </VRow>
  </div>
  <VSnackbar v-model="isSnackbarVisible" timeout="3000" location="top end" :color="snackbarColor">
    <div class="text-center">
      {{ snacMsg }}
    </div>
  </VSnackbar>
</template>

<style lang="scss">
@use "@core/scss/template/pages/page-auth.scss";
</style>

<route lang="yaml">
meta:
  layout: blank
  action: read
  subject: Auth
  redirectIfLoggedIn: false
</route>
