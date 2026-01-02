<script setup>
import { VNodeRenderer } from '@layouts/components/VNodeRenderer'
import { themeConfig } from '@themeConfig'
import {
  requiredValidator,
} from '@validators'

import axios from '@axios'
import { ref } from 'vue'

const route = useRoute()
const router = useRouter()

const refVForm = ref()
const otp = ref('') // Initialize otp with an empty string
const email = ref('')
const snacMsg = ref('')
const isSnackbarVisible = ref(false)
const disableSend = ref(false)
const disableVerify = ref(true)
const snackbarColor = ref('')

const onSubmit = () => {
  refVForm.value?.validate().then(({ valid: isValid }) => {
    if (isValid) {
      verify()
    }
  })
}


const resendVisible = ref(true)
const numericValidator = v => /^\d+$/.test(v) || 'Only digits are allowed for OTP'

const userData = JSON.parse(localStorage.getItem('userData'))

const userEmail = JSON.parse(localStorage.getItem('userEmail') || '{}')


const verify = () => {
  axios.post('/api/auth/verifyOTP/', {
    email: userData.email ?? userEmail,
    otp: otp.value,
  }).then(r => {
    if (r.status == 200) {
      snacMsg.value = `${email.value} Verifed successfully.`
      isSnackbarVisible.value = true

      localStorage.setItem('userData', JSON.stringify(r.data.user))

      setTimeout(() => {
        router.push({ name: 'dashboards-analytics' })
      }, 3000)

    }

    return null
  }).catch(e => {
    resendVisible.value = false

    console.error(e)
    snacMsg.value = 'Error verifying the otp! please try again'
    isSnackbarVisible.value = true
  })
}

const resendOtp = () => {
  if (!resendVisible.value) {
    axios.post('/api/auth/resend-otp/', {
      email: userData.email ?? userEmail,
      otp: otp.value,
    }).then(r => {
      if (r.status == 200) {

        snacMsg.value = `OTP resent successfully`
        isSnackbarVisible.value = true
      }

      return null
    }).catch(e => {
      console.error(e)
      snacMsg.value = 'Error resent the otp! please try again'
      isSnackbarVisible.value = true
    })

  }
}

const SendOTP = () => {
  axios.post('/api/auth/forgot-password/', {
    email: userData.email,
  }).then(r => {
    if (r.status == 200) {
      disableVerify.value = false
      disableSend.value = true
      snacMsg.value = `A new OTP has been sent to ${userData.email}, Please enter to reset your password`
      isSnackbarVisible.value = true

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
</script>

<template>
  <VRow class="auth-wrapper bg-surface" no-gutters>
    <VCol md="8" class="d-none d-md-flex">
      <div class="position-relative bg-background rounded-lg w-100 ma-8 me-0">
        <div class="d-flex align-center justify-center w-100 h-100">
          <VImg max-width="418" :src="authThemeImg" class="auth-illustration mt-16 mb-2" />
        </div>

        <VImg class="auth-footer-mask" :src="authThemeMask" />
      </div>
    </VCol>

    <VCol cols="12" md="4" class="auth-card-v2 d-flex align-center justify-center">
      <VCard flat :max-width="500" class="mt-12 mt-sm-0 pa-4">
        <VForm ref="refVForm" @submit.prevent="onSubmit">
          <VNodeRenderer :nodes="themeConfig.app.logo" class="mb-6" />

          <VCol cols="12">
            <p>Please check your email and enter the OTP:</p>
            <AppTextField ref="otpInput" v-model="otp" :rules="[requiredValidator, numericValidator]" label="Enter OTP"
              type="text" maxlength="6" />
          </VCol>

          <h5 class="text-h5 mb-1">
            Verify your email ✉️
          </h5>
          <p>
            Account activation OTP sent to your email address: {{ email }} Please enter the OTP inside to continue.
          </p>
          <VCol cols="12">
            <VBtn block type="submit" :disabled="disableVerify">
              Verify
            </VBtn>
          </VCol>
        </VForm>
        <!--
          <VBtn
          v-if="user_data != null"
          block
          to="/"
          class="mb-6"
          >
          Skip for now
          </VBtn> 
        -->
        <VCol cols="12">
          <VBtn block :disabled="disableSend" @click="SendOTP">
            Send OTP
          </VBtn>
        </VCol>


        <div class="d-flex align-center justify-center">
          <span :aria-disabled="resendVisible" class="me-1">Didn't get the mail?</span>
          <a href="#" :class="{ 'disabled-link': resendVisible }" @click.prevent="resendOtp">Resend</a>
        </div>
      </VCard>
    </VCol>
  </VRow>

  <VSnackbar v-model="isSnackbarVisible" timeout="3000" color="success">
    <div class="text-center">
      {{ snacMsg }}
    </div>
  </VSnackbar>
</template>

<style lang="scss">
@use "@core/scss/template/pages/page-auth.scss";

.disabled-link {
  pointer-events: none;
  opacity: 0.5;
  cursor: not-allowed;
}
</style>

<!-- 
  <route lang="yaml">
  meta:
  layout: blank
  </route> 
-->
<route lang="yaml">
  meta:
    layout: blank
    action: read
    subject: Auth
  </route>
