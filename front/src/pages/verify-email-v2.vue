<script setup>
import { ref, watch } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import axios from '@axios'
import { useAppAbility } from '@/plugins/casl/useAppAbility'
import { useGenerateImageVariant } from '@core/composable/useGenerateImageVariant'
import { themeConfig } from '@themeConfig'
import { VNodeRenderer } from '@layouts/components/VNodeRenderer'
import verifyImg from '/src/assets/petlioImages/3d-business-female-veterinarian-doctor-checking-dog-with-stethoscope.png'
import authV2MaskDark from '@images/pages/misc-mask-dark.png'
import authV2MaskLight from '@images/pages/misc-mask-light.png'
import appConfig from '@/services/appConfig'
import userDataSetup from "@/services/appConfig"

const authThemeMask = useGenerateImageVariant(authV2MaskLight, authV2MaskDark)
const route = useRoute()
const router = useRouter()
const ability = useAppAbility()

const resendCountdown = ref(30)
const countdownTimer = ref(null)
const resendVisible = ref(true)
const refVForm = ref()
const otp = ref(['', '', '', ''])

const snacMsg = ref('')
const isSnackbarVisible = ref(false)
const snackbarColor = ref('success')
const otpVerified = ref(false)

const forgot = JSON.parse(localStorage.getItem('forgot'))
const user_data = JSON.parse(localStorage.getItem('userData'))
const user_data1 = JSON.parse(localStorage.getItem('userData') || '{}')

const numericValidator = v => /^\d+$/.test(v) || 'Only digits are allowed for OTP'

const handleResponseError = (error) => {
  snacMsg.value = error.response?.data?.error || 'An error occurred'
  snackbarColor.value = 'error'
  isSnackbarVisible.value = true
}

const handleResponseSuccess = (response) => {
  snacMsg.value = response.data?.message || 'Success'
  snackbarColor.value = 'success'
  isSnackbarVisible.value = true
}

const startResendTimer = () => {
  clearInterval(countdownTimer.value)
  countdownTimer.value = setInterval(() => {
    if (resendCountdown.value > 0) {
      resendCountdown.value -= 1
    } else {
      resendVisible.value = false
      clearInterval(countdownTimer.value)
    }
  }, 1000)
}

startResendTimer()

watch(otp, (value) => {
  const joinedOtp = value.join('')
  if (joinedOtp.length === 4 && /^\d{4}$/.test(joinedOtp)) {
    verify()
  }
}, { deep: true })

function decodeJWT(token) {
  try {
    const base64Url = token.split('.')[1]
    const base64 = base64Url.replace(/-/g, '+').replace(/_/g, '/')
    const jsonPayload = decodeURIComponent(
      atob(base64)
        .split('')
        .map(c => '%' + c.charCodeAt(0).toString(16).padStart(2, '0'))
        .join('')
    )
    return JSON.parse(jsonPayload)
  } catch (e) {
    console.error("Invalid token format", e)
    return null
  }
}

// 1
const verify = () => {
  axios.post('/api/auth/ServiceProvider/verifyOTP/', {
    contact: user_data.contact,
    otp: otp.value.join(''),

  }).then(r => {
    if (r.status === 200) {
      console.log('LOGIN RES', r);

      const token = r.data.accessToken
      console.log('r.data.accessToken', r.data.accessToken);

      const decoded = decodeJWT(token)
      console.log('decoded:', decoded);

      if (decoded && decoded.exp) {
        const expiryTime = new Date(decoded.exp * 1000)
        const now = new Date()
        const timeLeft = Math.round((expiryTime - now) / 1000 / 60)
        console.log(`[DEBUG] Token expires at: ${expiryTime.toUTCString()}`)
        console.log(`[DEBUG] Minutes left until expiry: ${timeLeft} min`)
      }

      handleResponseSuccess(r)
      otpVerified.value = true
      appConfig.USER_ID = r.data.userData.id
      appConfig.user_role = r.data.userData.user_role
      localStorage.setItem('userData', JSON.stringify(r.data.userData))
      localStorage.setItem('userAbilities', JSON.stringify(r.data.userAbilities))
      localStorage.setItem('accessToken', JSON.stringify(r.data.accessToken))

      // localStorage.setItem('auth_token', JSON.stringify(r.data.tokens.auth))
      // localStorage.setItem('refreshToken', JSON.stringify(r.data.refreshToken))
      ability.update(r.data.userAbilities)
      appConfig.updateAppConfig()

      if (forgot) {
        router.push({ name: 'reset-password-v2' })
      } else {
        router.replace(route.query.to ? String(route.query.to) : '/')
        // 🔄 Force page reload after routing is complete
      setTimeout(() => {
        window.location.reload();
      }, 3000); // short delay to allow router change if needed
      }
    }
  }).catch(handleResponseError)
}

// const verify = () => {
//   axios.post('/api/auth/ServiceProvider/verifyOTP/', {
//     contact: user_data.contact,
//     otp: otp.value.join(''),
//   }).then(r => {
//     if (r.status === 200) {
//       console.log('LOGIN RES', r);

//       const { accessToken, refreshToken, userData, userAbilities } = r.data

//       // ✅ Store tokens in localStorage
//       localStorage.setItem('accessToken', accessToken)
//       localStorage.setItem('refreshToken', refreshToken)

//       // ✅ Store user info
//       localStorage.setItem('userData', JSON.stringify(userData))
//       localStorage.setItem('userAbilities', JSON.stringify(userAbilities))

//       // ✅ Set app config
//       otpVerified.value = true
//       appConfig.USER_ID = userData.id
//       appConfig.user_role = userData.user_role
//       ability.update(userAbilities)
//       appConfig.updateAppConfig()

//       // ✅ Redirect user
//       if (forgot) {
//         router.push({ name: 'reset-password-v2' })
//       } else {
//         router.replace(route.query.to ? String(route.query.to) : '/')
//       }
//     }
//   }).catch(handleResponseError)
// }

const resendOtp = () => {
  if (!resendVisible.value) {
    axios.post('/api/auth/ServiceProvider/resendOTP/', {
      contact: user_data1.contact,
    }).then(r => {
      if (r.status === 200) {
        snacMsg.value = `OTP resent successfully`
        snackbarColor.value = 'success'
        isSnackbarVisible.value = true
        resendVisible.value = true
        resendCountdown.value = 30
        startResendTimer()
      }
    }).catch(() => {
      snacMsg.value = 'Error resending the OTP! Please try again'
      snackbarColor.value = 'error'
      isSnackbarVisible.value = true
    })
  }
}

const moveToNext = (index, event) => {
  const value = event.target.value
  if (/^\d$/.test(value)) {
    otp.value[index] = value
    const nextInput = event.target.nextElementSibling
    if (nextInput) nextInput.focus()
  }
}


const handleKeydown = (index, event) => {
  if (event.key === 'Backspace') {
    if (!otp.value[index] && index > 0) {
      const prevInput = event.target.previousElementSibling
      if (prevInput) prevInput.focus()
    }
    otp.value[index] = ''
  }
}

</script>

<template>
  <VRow class="auth-wrapper bg-surface" no-gutters>
    <VCol md="8" class="d-none d-md-flex" id="logo">
      <div class="position-relative bg-background rounded-lg w-100 ma-8 me-0">
        <div class="d-flex align-center justify-center w-100 h-100">
          <VImg max-width="418" :src="verifyImg" class="auth-illustration mt-16 mb-2" />
        </div>

        <VImg class="auth-footer-mask" :src="authThemeMask" />
      </div>
    </VCol>

    <VCol cols="12" md="4" class="auth-card-v2 d-flex align-center justify-center">
      <VCard flat :max-width="500" class="mt-12 mt-sm-0 pa-4">
        <VForm ref="refVForm">
          <VNodeRenderer :nodes="themeConfig.app.logo" class="mb-2 text-center" />
          <VCol cols="12">
            <h5 class="text-h5 mb-1 text-center">
              OTP Verification
            </h5>
            <p style="text-align: center;">Please enter the OTP sent to your phone number</p>
            <OtpInput v-model="otp" :maxlength="4" :disabled="otpVerified" />
            <div class="otp-verification">
              <div class="otp-inputs d-flex justify-center gap-2 my-4">
                <input v-for="(_, index) in 4" :key="index" type="text" maxlength="1" class="otp-box"
                  :value="otp[index]" @input="moveToNext(index, $event)" @keydown="handleKeydown(index, $event)" />
              </div>

            </div>
          </VCol>
        </VForm>
        <p class="text-center">Resend available in {{ resendCountdown }} seconds</p>
        <div class="d-flex align-center justify-center">
          <span :aria-disabled="resendVisible" class="me-1">Didn't receive the SMS?</span>
          <a href="#" :class="{ 'disabled-link': resendVisible }" @click.prevent="resendOtp">Resend</a>
        </div>
      </VCard>
    </VCol>
  </VRow>

  <VSnackbar v-model="isSnackbarVisible" timeout="3000" location="top end" :color="snackbarColor">
    <div class="text-center">
      {{ snacMsg }}
    </div>
  </VSnackbar>
</template>

<style scoped lang="scss">
@use "@core/scss/template/pages/page-auth.scss";


.otp-box {
  width: 3rem;
  height: 3rem;
  text-align: center;
  font-size: 1.5rem;
  border: 1px solid #ccc;
  border-radius: 6px;
}

.disabled-link {
  pointer-events: none;
  opacity: 0.5;
  cursor: not-allowed;
}

.otp-verification {
  text-align: center;
  padding: 20px;
}

.otp-inputs input {
  width: 40px;
  height: 40px;
  margin: 0 5px;
  font-size: 1.5em;
  text-align: center;
  background-color: None;
  border: solid rgb(115, 103, 240, 1) 0.09rem;
}

button {
  margin-top: 10px;
}

.error {
  color: red;
}

.success {
  color: green;
}

#logo {
  text-align: center !important;
}
</style>

<route lang="yaml">
  meta:
    layout: blank
    action: read
    subject: Auth
</route>

<!-- <script setup>
import { useAppAbility } from '@/plugins/casl/useAppAbility'
import { useGenerateImageVariant } from '@core/composable/useGenerateImageVariant'
import authV2MaskDark from '@images/pages/misc-mask-dark.png'
import authV2MaskLight from '@images/pages/misc-mask-light.png'
import { VNodeRenderer } from '@layouts/components/VNodeRenderer'
import { themeConfig } from '@themeConfig'
import verifyImg from '/src/assets/petlioImages/3d-business-female-veterinarian-doctor-checking-dog-with-stethoscope.png'
const authThemeMask = useGenerateImageVariant(authV2MaskLight, authV2MaskDark)
import {
  requiredValidator,
} from '@validators'
import axios from '@axios'
import { ref, watch } from 'vue'
import appConfig from '@/services/appConfig'
import userDataSetup from "@/services/appConfig"; // Importing the fil


const route = useRoute()
const router = useRouter()
const ability = useAppAbility()
const resendCountdown = ref(30)
const countdownTimer = ref(null)
const resendVisible = ref(true)
const refVForm = ref()
const otp = ref(Array(4))
const snacMsg = ref('')
const isSnackbarVisible = ref(false)
const snackbarColor = ref('success')
const otpVerified = ref(false)
const numericValidator = v => /^\d+$/.test(v) || 'Only digits are allowed for OTP'
const forgot = JSON.parse(localStorage.getItem('forgot'))
const user_data = JSON.parse(localStorage.getItem('userData'))
const user_data1 = JSON.parse(localStorage.getItem('userData') || '{}')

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

const startResendTimer = () => {
  clearInterval(countdownTimer.value);
  countdownTimer.value = setInterval(() => {
    if (resendCountdown.value > 0) {
      resendCountdown.value -= 1;
    } else {
      resendVisible.value = false;
      clearInterval(countdownTimer.value);
    }
  }, 1000);
}
watch(startResendTimer)

const verify = () => {
  axios.post('/api/auth/ServiceProvider/verifyOTP/', {
    contact: user_data.contact,
    otp: otp.value.toString().replace(/,/g, ''),
  }).then(r => {
    if (r.status === 200) {
      handleResponseSuccess(r)
      otpVerified.value = true

      if (user_data != null) {
        if (user_data.contact != null) {

          appConfig.USER_ID = r.data.userData.id
          appConfig.user_role = r.data.userData.user_role

          const { user_role, USER_ID, USER_EMAIL, userRolesAndPermissions, SERVICE_COUNT } = userDataSetup;

          localStorage.setItem('userData', JSON.stringify(r.data.userData))
          appConfig.updateAppConfig();
          localStorage.setItem('userAbilities', JSON.stringify(r.data.userAbilities))
          ability.update(r.data.userAbilities)

          router.replace(route.query.to ? String(route.query.to) : '/')

        }
      }
      else if (forgot != null) {
        router.push({ name: 'reset-password-v2' })
      }
      else {
        router.push({ name: 'login' })
      }
    }

    return null
  }).catch(e => {
    handleResponseError(e)
    console.log(e)

    // resendVisible.value=false
    if (e.response.status == 400) {
      handleResponseError(e)

    }
  })
}

const visibleResend = () => {
  setTimeout(() => {
    snacMsg.value = 'Did not receive OTP? Click On `Resend` to receive a New OTP.'
    snackbarColor.value = 'error'
    isSnackbarVisible.value = true
    resendVisible.value = false

  }, 30000)
}
visibleResend()

const resendOtp = () => {
  if (!resendVisible.value) {
    axios.post('/api/auth/ServiceProvider/resendOTP/', {
      contact: user_data1.contact,
    }).then(r => {
      if (r.status == 200) {

        snacMsg.value = `OTP resent successfully`
        snackbarColor.value = 'success'
        isSnackbarVisible.value = true
        resendVisible.value = true
        resendCountdown.value = 30
        startResendTimer()
      }

      return null
    }).catch(e => {
      console.error(e)
      snacMsg.value = 'Error resending the otp! please try again'
      snackbarColor.value = 'error'
      isSnackbarVisible.value = true
    })

  }
}

// const moveToNext = (index, event) => {
//   if (event.target.value && index < otp.value.length - 1) {
//     const nextInput = event.target.nextElementSibling;
//     if (nextInput) nextInput.focus();
//   }
// };

// // Place this outside of the moveToNext function
// watch(otp, (newValue) => {
//   const allFilled = newValue.every(value => value !== null && value !== '');
//   if (allFilled && newValue.length === 4) {
//     console.log('All entered OTP values are valid.');
//     verify();
//   } else {
//     console.log('Some OTP values are empty or invalid.');
//   }
// });

 watch(otp.value, (newValue, oldValue) => {
    console.log('newValue',newValue);
    
    if (newValue.length > 0 && newValue.length <= 4) {
      const allFilled = [...otp.value].every(value => value !== null && value !== '');
      console.log('lll',allFilled,otp.value,otp.value.length,(allFilled && otp.value.length === 4));
      
      if (allFilled && otp.value.length === 4) {
        console.log('All entered OTP values are valid.');
        verify();
      } else {
        console.log('Some OTP values are empty or invalid.');
      }
    }
  });

const moveToNext = (index, event) => {
  if (event.target.value && index < otp.value.length - 1) {
    const nextInput = event.target.nextElementSibling;
    if (nextInput) nextInput.focus();
  }

  // watch(otp.value, (newValue, oldValue) => {
  //   console.log('newValue',newValue);
    
  //   if (newValue.length > 0 && newValue.length <= 4) {
  //     const allFilled = [...otp.value].every(value => value !== null && value !== '');
  //     console.log('lll',allFilled,otp.value.length,(allFilled && otp.value.length === 4));
      
  //     if (allFilled && otp.value.length === 4) {
  //       console.log('All entered OTP values are valid.');
  //       verify();
  //     } else {
  //       console.log('Some OTP values are empty or invalid.');
  //     }
  //   }
  // });
};

const handleKeydown = (index, event) => {
  if (event.key === 'Backspace') {
    if (!otp.value[index] && index > 0) {
      const prevInput = event.target.previousElementSibling;
      if (prevInput) prevInput.focus();
    }
    otp.value[index] = '';
  }
};
</script> -->