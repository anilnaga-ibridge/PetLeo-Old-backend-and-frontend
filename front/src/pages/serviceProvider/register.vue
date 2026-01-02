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
import {
  mobileNumberValidator,
  requiredValidator
} from '@validators'
import { VForm } from 'vuetify/components/VForm'
import loginImg from '/src/assets/petlioImages/3d-business-female-veterinarian-with-dog.png'
import logo from '@/assets/petlioImages/gptlogo.png'

// import logo from '/src/assets/petlioImages/icons8-puppy-100.png'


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
const fullName = ref()
const services = ref([])
const serviceItems = ref([])
const is_superadmin_registration = ref(false)
const companyRadio = ref(false)
const individualRadio = ref(false)
const role = ref()


watch(role, (newValue, oldValue) => {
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


const Register = async () => {
  await axios.post('/api/auth/ServiceProvider/register/', {
    contact: contact.value,
    fullName: fullName.value,
    services: services.value,
    is_superadmin_registration: is_superadmin_registration.value,
    user_role: role.value,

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
handleResponseSuccess(r);
      // snacMsg.value = `A new OTP has been sent to ${contact.value}, Please enter to verify`
      // snackbarColor.value = 'success'
      // isSnackbarVisible.value = true

      setTimeout(() => {
        router.push({ name: 'verify-email-v2' })

      }, 2000)
    }

    return null
  }).catch(e => {
    console.error(e)
    if (e.response.status == 400) {
      snacMsg.value = `User with this Contact already exists! Please proceed to Login.`
      snackbarColor.value = 'error'
      isSnackbarVisible.value = true
    } else {
      snacMsg.value = `Error sending the OTP! please try again`
      snackbarColor.value = 'error'
      isSnackbarVisible.value = true
    }
  })
}

const onSubmit = () => {
  refVForm.value?.validate().then(({ valid: isValid }) => {
    if (isValid)
      Register()
  })
}
</script>

<template>
  <section>
    <VRow no-gutters class="auth-wrapper bg-surface">
      <VCol lg="8" class="d-none d-lg-flex">
        <div class="position-relative bg-background rounded-lg w-100 ma-8 me-0">
          <div class="d-flex align-center justify-center w-100 h-100">
            <VImg max-width="505" :src="loginImg" class="auth-illustration mt-16 mb-2" />
          </div>

          <VImg :src="authThemeMask" class="auth-footer-mask" />
        </div>
      </VCol>

      <VCol cols="12" lg="4" class="auth-card-v2 d-flex align-center justify-center">
        <VCard flat :max-width="500" class="mt-12 mt-sm-0 pa-4">

          <VCardText>
            <!-- <VNodeRenderer :nodes="themeConfig.app.logo" class="mb-6" /> -->
            <VImg :src="logo" class="mb-6" style="height: 130px;" />
            <h5 class="text-h5 mb-1">
              Adventure starts here 🚀
            </h5>
          </VCardText>

          <VCardText>
            <VForm ref="refVForm" @submit.prevent="onSubmit">
              <VRow>
                <VCol cols="12" class="d-flex align-center text-primary">
                  <AppTextField v-model="fullName" label="Full Name" autofocus :rules="[requiredValidator]" />
                </VCol>

                <!-- Phone Number -->
                <VCol cols="12" class="d-flex align-center text-primary">
                  <AppTextField v-model="contact" label="Contact" autofocus
                    :rules="[requiredValidator, mobileNumberValidator]" :maxlength="10" />
                </VCol>

                <VCol cols="12" class="d-flex align-center text-primary">
                  <VRadioGroup v-model="role" inline :rules="[requiredValidator]">
                    <VRadio label="Individual" value="individual" density="compact" />
                    <VRadio label="Company" value="company" density="compact" />
                  </VRadioGroup>
                </VCol>


                <VCol cols="12" class="text-center">
                  <VBtn block type="submit">
                    Register
                  </VBtn>
                </VCol>

                <!-- create account -->
                <VCol cols="12" class="text-center">
                  <span>Already have an account?</span>
                  <RouterLink class="text-primary ms-2" :to="{ name: 'serviceProvider-login' }">
                    Login
                  </RouterLink>
                </VCol>

                <VCol cols="12" class="text-center">
                  <AuthProvider />
                </VCol>
              </VRow>
            </VForm>
          </VCardText>
        </VCard>
      </VCol>
    </VRow>
    <VSnackbar v-model="isSnackbarVisible" timeout="3000" :color="snackbarColor">
      <div class="text-center">
        {{ snacMsg }}
      </div>
    </VSnackbar>
  </section>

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
