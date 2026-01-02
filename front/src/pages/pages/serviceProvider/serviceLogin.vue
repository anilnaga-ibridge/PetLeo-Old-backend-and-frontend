<script setup>
import { useAppAbility } from '@/plugins/casl/useAppAbility'
import axios from '@axios'
import { useGenerateImageVariant } from '@core/composable/useGenerateImageVariant'
import authV2LoginIllustrationBorderedDark from '@images/pages/auth-v2-login-illustration-bordered-dark.png'
import authV2LoginIllustrationBorderedLight from '@images/pages/auth-v2-login-illustration-bordered-light.png'
import authV2LoginIllustrationDark from '@images/pages/auth-v2-login-illustration-dark.png'
import authV2LoginIllustrationLight from '@images/pages/auth-v2-login-illustration-light.png'
import authV2MaskDark from '@images/pages/misc-mask-dark.png'
import authV2MaskLight from '@images/pages/misc-mask-light.png'
import { VNodeRenderer } from '@layouts/components/VNodeRenderer'
import { themeConfig } from '@themeConfig'
import {
  mobileNumberValidator,
  requiredValidator
} from '@validators'
import { VForm } from 'vuetify/components/VForm'

const authThemeImg = useGenerateImageVariant(authV2LoginIllustrationLight, authV2LoginIllustrationDark, authV2LoginIllustrationBorderedLight, authV2LoginIllustrationBorderedDark, true)
const authThemeMask = useGenerateImageVariant(authV2MaskLight, authV2MaskDark)
const isPasswordVisible = ref(false)
const route = useRoute()
const router = useRouter()
const ability = useAppAbility()

const errors = ref({
  email: undefined,
  password: undefined,
})

const refVForm = ref()
const email = ref('admin@demo.com')
const password = ref('admin')
const rememberMe = ref(false)
const isSnackbarVisible = ref(false)
const snacMsg = ref('')
const snackbarColor = ref('success')
const contact = ref()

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
  await axios.post('/api/auth/ServiceProvider/login/', {
    contact: contact.value,
    // contactName: contactName.value,
  }).then(r => {
    if (r.status == 201) {
      snacMsg.value = `Please check your mobile, an OTP has been sent to ${contact.value}`
      snackbarColor.value = 'success'
      isSnackbarVisible.value = true

      const { user_data, userAbilities } = r.data

      localStorage.setItem('userData', JSON.stringify(user_data))
      localStorage.setItem('userAbilities', JSON.stringify(userAbilities))
      ability.update(userAbilities)

      setTimeout(() => {
        router.push({ name: 'verify-email-v2' })
      }, 2000)

    } else if (r.status == 200) {
      const { user_data, userAbilities } = r.data


      localStorage.setItem('userData', JSON.stringify(user_data))
      localStorage.setItem('userAbilities', JSON.stringify(userAbilities))

      ability.update(userAbilities)

      handleResponseSuccess(r)

      // snacMsg.value = `A new OTP has been sent to ${contact.value}, Please enter to verify`
      // snackbarColor.value = 'success'
      // isSnackbarVisible.value = true

      setTimeout(() => {
        router.push({ name: 'verify-email-v2' })

      }, 2000)
    }

    return null
  }).catch(e => {
    console.log(e)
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



const onSubmit = () => {
  refVForm.value?.validate().then(({ valid: isValid }) => {
    if (isValid)
      login()
  })
}
</script>

<template>
  <div class="d-flex justify-center flex-wrap gap-3">
    <VRow no-gutters class="auth-wrapper bg-surface">
      <VCol lg="8" class="d-none d-lg-flex">
        <div class="position-relative bg-background rounded-lg w-100 ma-8 me-0">
          <div class="d-flex align-center justify-center w-100 h-100">
            <VImg max-width="505" :src="authThemeImg" class="auth-illustration mt-16 mb-2" />
          </div>

          <VImg :src="authThemeMask" class="auth-footer-mask" />
        </div>
      </VCol>

      <VCol cols="12" lg="4" class="auth-card-v2 d-flex align-center justify-center">
        <VCard flat :max-width="500" class="mt-12 mt-sm-0 pa-4">
          <VCardText>
            <VNodeRenderer :nodes="themeConfig.app.logo" class="mb-6" />

            <h5 class="text-h5 mb-1">
              Welcome to <span class="text-capitalize"> {{ themeConfig.app.title }} </span>! 👋🏻
            </h5>
            <p class="mb-0">
              Please sign-in to your account and start the adventure
            </p>
          </VCardText>

          <!-- <VCardText>
            <VAlert color="primary" variant="tonal">
              <p class="text-caption mb-2">
                Admin Email: <strong>admin@demo.com</strong> / Pass: <strong>admin</strong>
              </p>
              <p class="text-caption mb-0">
                Client Email: <strong>client@demo.com</strong> / Pass: <strong>client</strong>
              </p>
            </VAlert>
          </VCardText> -->

          <VCardText>
            <VForm ref="refVForm" @submit.prevent="onSubmit">
              <VRow>
                <!-- Phone Number -->
                <VCol cols-12 class="d-flex align-center text-primary">
                  <AppTextField v-model="contact" label="Phone number" autofocus
                    :rules="[requiredValidator, alphaDashValidator, mobileNumberValidator]" :maxlength="10" />
                </VCol>

                <VCol cols="12" class="text-center">

                  <VBtn block type="submit">
                    Login
                  </VBtn>
                </VCol>

                <!-- create account -->


                <VCol cols="12" class="text-center">
                  <span>New on our platform?</span>
                  <RouterLink class="text-primary ms-2" :to="{ name: 'serviceProvider-serviceRegister' }">
                    Create an account
                  </RouterLink>
                </VCol>



                <!--
                  <VCol
                  cols="12"
                
                  class="d-flex align-center"
                  >
                  <VDivider />
                  <span class="mx-4">or</span>
                  <VDivider />
                  </VCol>  
                -->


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
  <VSnackbar v-model="isSnackbarVisible" timeout="3000" :color="snackbarColor">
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
  redirectIfLoggedIn: true
</route>
