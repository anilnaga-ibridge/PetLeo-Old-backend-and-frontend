<script setup>
import authV1BottomShape from '@images/svg/auth-v1-bottom-shape.svg?raw'
import authV1TopShape from '@images/svg/auth-v1-top-shape.svg?raw'
import { VNodeRenderer } from '@layouts/components/VNodeRenderer'
import { themeConfig } from '@themeConfig'
import axios from '@axios'
// const form = ref({ email: '' })
const route = useRoute()
const router = useRouter()

const refVForm = ref()
const contact = ref('')
const email = ref('')
const newPassword = ref('')

const isSnackbarVisible = ref(false)
const snacMsg = ref('')
const snackbarColor = ref('success')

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

const onSubmit = async () => {
  refVForm.value?.validate().then(({ valid: isValid }) => {
    if (isValid) {
      const response = axios.post(`/api/auth/SuperAdmin/forgot-password/`, {
      email: email.value,
      // newPassword: newPassword.value,
    })
    if (response.status == 200) {
      handleResponseSuccess(response)

      // localStorage.setItem('userEmail', JSON.stringify(email.value))
      localStorage.setItem('forgot', JSON.stringify(contact.value))

      setTimeout(() => {
        router.push({ name: 'verify-email-v2' })

        // Redirect to `to` query if exist or redirect to index route
        // router.replace(route.query.to ? String(route.query.to) : '/')
      }, 3000)
    }
  }
  return null
  }).catch(e => {
    console.error(e)
    handleResponseError(e)
  })
}

</script>

<template>
  <sections>
    <div class="auth-wrapper d-flex align-center justify-center pa-4">
    <div class="position-relative my-sm-16">
      <!-- 👉 Top shape -->
      <VNodeRenderer
        :nodes="h('div', { innerHTML: authV1TopShape })"
        class="text-primary auth-v1-top-shape d-none d-sm-block"
      />

      <!-- 👉 Bottom shape -->
      <VNodeRenderer
        :nodes="h('div', { innerHTML: authV1BottomShape })"
        class="text-primary auth-v1-bottom-shape d-none d-sm-block"
      />

      <!-- 👉 Auth card -->
      <VCard
        class="auth-card pa-4"
        max-width="448"
      >
        <VCardItem class="justify-center">
          <template #prepend>
            <div class="d-flex">
              <VNodeRenderer :nodes="themeConfig.app.logo" />
            </div>
          </template>

          <VCardTitle class="font-weight-bold text-capitalize text-h5 py-1">
            {{ themeConfig.app.title }}
          </VCardTitle>
        </VCardItem>

        <VCardText class="pt-2">
          <h5 class="text-h5 mb-1">
            Forgot Password? 🔒
          </h5>
          <p class="mb-0">
            Enter your email and we'll send you instructions to reset your password
          </p>
        </VCardText>

        <VCardText>
          <!-- <VForm @submit.prevent="() => {}"> -->
            <VForm ref="refVForm" @submit.prevent="onSubmit">
            <VRow>
              <!-- email -->
              <VCol cols="12">
                <AppTextField
                  v-model="email"
                  autofocus
                  label="Email"
                  type="email"
                />
              </VCol>

              <!-- reset password -->
              <VCol cols="12">
                <VBtn
                  block
                  type="submit"
                >
                  Send Reset Link
                </VBtn>
              </VCol>

              <!-- back to login -->
              <VCol cols="12">
                <RouterLink
                  class="d-flex align-center justify-center"
                  :to="{ name: 'superAdmin-adminLogin' }"
                >
                  <VIcon
                    icon="tabler-chevron-left"
                    class="flip-in-rtl"
                  />
                  <span>Back to login</span>
                </RouterLink>
              </VCol>
            </VRow>
          </VForm>
        </VCardText>
      </VCard>
    </div>
  </div>
  </sections>

  <VSnackbar v-model="isSnackbarVisible" timeout="3000" :color="snackbarColor">
    <div class="centre">
      {{ snacMsg }}
    </div>
  </VSnackbar>
</template>

<style lang="scss">
@use "@core/scss/template/pages/page-auth.scss";
</style>

<!-- <route lang="yaml">
meta:
  layout: blank
</route> -->

<route lang="yaml">
  meta:
    layout: blank
    action: read
    subject: Auth
    redirectIfLoggedIn: false
  </route>