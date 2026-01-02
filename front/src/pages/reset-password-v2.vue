<script setup>
import axios from '@axios'
import { useGenerateImageVariant } from '@core/composable/useGenerateImageVariant'
import authV2ResetPasswordIllustrationDark from '@images/pages/auth-v2-reset-password-illustration-dark.png'
import authV2ResetPasswordIllustrationLight from '@images/pages/auth-v2-reset-password-illustration-light.png'
import authV2MaskDark from '@images/pages/misc-mask-dark.png'
import authV2MaskLight from '@images/pages/misc-mask-light.png'
import { VNodeRenderer } from '@layouts/components/VNodeRenderer'
import { themeConfig } from '@themeConfig'
import { useRouter } from 'vue-router'

const router = useRouter()

const form = ref({
  newPassword: '',

  // confirmPassword: '',
})

const authThemeImg = useGenerateImageVariant(authV2ResetPasswordIllustrationLight, authV2ResetPasswordIllustrationDark)
const authThemeMask = useGenerateImageVariant(authV2MaskLight, authV2MaskDark)
const isPasswordVisible = ref(false)
const isConfirmPasswordVisible = ref(false)

const refVForm = ref()
const newPassword = ref('')
const isSnackbarVisible = ref(false)
const snacMsg = ref('')
const snackbarColor = ref('success')
const forgot = JSON.parse(localStorage.getItem('forgot') || '{}')

const resetPassword = () => {
  axios.post('/api/auth/ServiceProvider/reset-password/', {
    contact: forgot,
    newPassword: newPassword.value,
  }).then(r => {
    if (r.status == 200) {
      snacMsg.value = `Reset password successfull.`
      isSnackbarVisible.value = true

      setTimeout(() => {
        localStorage.removeItem('forgot')
        router.push({ name: 'serviceLogin' })

        // Redirect to `to` query if exist or redirect to index route
        // router.replace(route.query.to ? String(route.query.to) : '/')
      }, 3000)
    }

    return null
  }).catch(e => {
    console.error(e)
    if (e.response.status == 400) {
      snacMsg.value = `Invalid credentials!`
      snackbarColor.value = 'error'
      isSnackbarVisible.value = true
    } else {
      snacMsg.value = `Error logging in! please try again`
      snackbarColor.value = 'error'
      isSnackbarVisible.value = true
    }
  })
}

const onSubmit = () => {
  refVForm.value?.validate().then(({ valid: isValid }) => {

    if (isValid)
      resetPassword()
  })
}
</script>

<template>
  <VRow no-gutters class="auth-wrapper bg-surface">
    <VCol md="8" class="d-none d-md-flex">
      <div class="position-relative bg-background rounded-lg w-100 ma-8 me-0">
        <div class="d-flex align-center justify-center w-100 h-100">
          <VImg max-width="400" :src="authThemeImg" class="auth-illustration mt-16 mb-2" />
        </div>

        <VImg class="auth-footer-mask" :src="authThemeMask" />
      </div>
    </VCol>

    <VCol cols="12" md="4" class="auth-card-v2 d-flex align-center justify-center">
      <VCard flat :max-width="500" class="mt-12 mt-sm-0 pa-4">
        <VCardText>
          <VNodeRenderer :nodes="themeConfig.app.logo" class="mb-6" />

          <h5 class="text-h5 mb-1">
            Reset Password 🔒
          </h5>
          <p class="mb-0">
            for <span class="font-weight-bold">john.doe@email.com</span>
          </p>
        </VCardText>

        <VCardText>
          <VForm ref="refVForm" @submit.prevent="onSubmit">
            <VRow>
              <!-- password -->
              <VCol cols="12">
                <AppTextField v-model="newPassword" autofocus label="New Password"
                  :type="isPasswordVisible ? 'text' : 'password'"
                  :append-inner-icon="isPasswordVisible ? 'tabler-eye-off' : 'tabler-eye'"
                  @click:append-inner="isPasswordVisible = !isPasswordVisible" />
              </VCol>

              <!-- Confirm Password -->
              <VCol cols="12">
                <AppTextField v-model="form.confirmPassword" label="Confirm Password"
                  :type="isConfirmPasswordVisible ? 'text' : 'password'"
                  :append-inner-icon="isConfirmPasswordVisible ? 'tabler-eye-off' : 'tabler-eye'"
                  @click:append-inner="isConfirmPasswordVisible = !isConfirmPasswordVisible" />
              </VCol>

              <!-- Set password -->
              <VCol cols="12">
                <VBtn block type="submit">
                  Set New Password
                </VBtn>
              </VCol>

              <!-- back to login -->
              <VCol cols="12">
                <RouterLink class="d-flex align-center justify-center" :to="{ name: 'pages-authentication-login-v2' }">
                  <VIcon icon="tabler-chevron-left" class="flip-in-rtl" />
                  <span>Back to login</span>
                </RouterLink>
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
