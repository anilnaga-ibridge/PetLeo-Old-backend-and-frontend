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
    alphaDashValidator,
    emailValidator,
    mobileNumberValidator,
    requiredValidator
} from '@validators'
import { VForm } from 'vuetify/components/VForm'
import loginImg from '/src/assets/petlioImages/3d-business-female-veterinarian-with-dog.png'
import logo from '/src/assets/petlioImages/icons8-puppy-100.png'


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
const email = ref('test669922@gmail.com')
const password = ref('admin')
const rememberMe = ref(false)
const isSnackbarVisible = ref(false)
const snacMsg = ref('')
const snackbarColor = ref('success')
const contact = ref()
const fullName = ref()

const login = async () => {
    await axios.post('/api/auth/Customer/add/', {
        email: email.value,
        contact: contact.value,
        contactName: fullName.value,
    }).then(r => {
        if (r.status == 201) {
            snacMsg.value = `Please check your Email, a Link has been sent to ${email.value}`
            snackbarColor.value = 'success'
            isSnackbarVisible.value = true

            const { userData, userAbilities } = r.data


            localStorage.setItem('userData', JSON.stringify(userData))
            localStorage.setItem('userAbilities', JSON.stringify(userAbilities))
            ability.update(userAbilities)

            //   setTimeout(() => {
            //     router.push({ name: 'verify-email-v2' })
            //   }, 2000)

        } else if (r.status == 200) {
            const { userData, userAbilities } = r.data


            localStorage.setItem('userData', JSON.stringify(userData))
            localStorage.setItem('userAbilities', JSON.stringify(userAbilities))

            ability.update(userAbilities)

            snacMsg.value = `A new Link has been sent to ${email.value}.`
            snackbarColor.value = 'success'
            isSnackbarVisible.value = true

            //   setTimeout(() => {
            //     router.push({ name: 'verify-email-v2' })
            //   }, 2000)
        }

        return null
    }).catch(e => {
        console.error(e)
        if (e.response.status == 400) {
            snacMsg.value = `User with this Contact/email already exists! Please proceed to Login.`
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
            login()
    })
}
</script>

<template>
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
                    <VImg :src="logo" class="mb-6" style="height: 90px;" />
                    <h5 class="text-h5 mb-1">
                        Adventure starts here 🚀
                    </h5>
                    <!-- <p class="mb-0">
            Make your app management easy and fun!
          </p> -->
                </VCardText>

                <!--
            <VCardText>
            <VAlert
            color="primary"
            variant="tonal"
            >
            <p class="text-caption mb-2">
            Admin Email: <strong>admin@demo.com</strong> / Pass: <strong>admin</strong>
            </p>
            <p class="text-caption mb-0">
            Client Email: <strong>client@demo.com</strong> / Pass: <strong>client</strong>
            </p>
            </VAlert>
            </VCardText> 
          -->
                <VCardText>
                    <VForm ref="refVForm" @submit.prevent="onSubmit">
                        <VRow>
                            <VCol cols="12" class="d-flex align-center text-primary">
                                <AppTextField v-model="fullName" label="Name" autofocus
                                    :rules="[requiredValidator, alphaDashValidator]" />
                            </VCol>

                            <VCol cols="12" class="d-flex align-center text-primary">
                                <AppTextField v-model="email" label="Name" autofocus
                                    :rules="[requiredValidator, emailValidator]" />
                            </VCol>

                            <!-- Phone Number -->
                            <VCol cols="12" class="d-flex align-center text-primary">
                                <AppTextField v-model="contact" label="Contact" autofocus
                                    :rules="[requiredValidator, mobileNumberValidator]" :maxlength="10" />
                            </VCol>


                            <!-- password -->
                            <VCol cols="12" class="text-center">
                                <!--
                    <AppTextField
                    v-model="password"
                    label="Password"
                    :rules="[requiredValidator]"
                    :type="isPasswordVisible ? 'text' : 'password'"
                    :error-messages="errors.password"
                    :append-inner-icon="isPasswordVisible ? 'tabler-eye-off' : 'tabler-eye'"
                    @click:append-inner="isPasswordVisible = !isPasswordVisible"
                    /> 
                  -->

                                <!-- <div class="d-flex align-center flex-wrap justify-space-between mt-2 mb-4"> -->
                                <!--
                    <VCheckbox
                    v-model="rememberMe"
                    label="Remember me"
                    /> 
                  -->
                                <!--
                    <RouterLink
                    class="text-primary ms-2 mb-1"
                    :to="{ name: 'forgot-password' }"
                    >
                    Forgot Password?
                    </RouterLink> 
                  -->
                                <!-- </div> -->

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
