<!-- eslint-disable sonarjs/no-duplicated-branches -->
<!-- eslint-disable sonarjs/no-identical-conditions -->
<script setup>
import { useAppAbility } from '@/plugins/casl/useAppAbility'
import Step1 from '@/views/service-provider-register/property-listing/step1.vue'
import Step2 from '@/views/service-provider-register/property-listing/step2.vue'
import Step3 from '@/views/service-provider-register/property-listing/step3.vue'
import Step4 from '@/views/service-provider-register/property-listing/step4.vue'

// import Step5 from '@/views/service-provider-register/property-listing/step5.vue'
import axios from '@axios'

//do you remember where we did that? that could help here  that is 


//validation
const propertyListingSteps = [
  {
    title: 'Step 1',
    subtitle: 'Your Name/Email/Contact',
    icon: 'tabler-users',
  },
  {
    title: 'Step 2',
    subtitle: 'verify OTP',
    icon: 'tabler-home',
  },
  {
    title: 'Step 3',
    subtitle: "User's ID verification/Upload ID card",
    icon: 'tabler-bookmarks',
  },
  {
    title: 'Step 4',
    subtitle: 'Enter Your Business Details',
    icon: 'tabler-map-pin',
  },
  {
    title: 'Step 5',
    subtitle: 'Set password',
    icon: 'tabler-map-pin',
  },

  // {
  //   title: 'Price Details',
  //   subtitle: 'Expected Price',
  //   icon: 'tabler-currency-dollar',
  // },
]


const propertyListingData = ref({
  step1: {
    fullName: '',
    email: '',
    contact: '',
    age: '',
    gender: '',
  },
  step2: {
    otp: '',
  },
  step3: {
    id_card_front: '',
    id_card_back: '',
  },
  step4: {
    organization_name: '',

    // organization_type: '',
    organizationEmail: '',
    business_registration_documents: '',
    veterinary_licence_info: '',
    additional_or_training_certificates: '',
    address: '',
    services: [],
    serviceOptions: [],
    locationUrl: '',
    pincode: '',
    landmark: '',
    city: '',
    state: '',
  },

  // step5: {
  //   password: '',
  // },
  propertyFeatures: {
    bedroomCount: '',
    floorNo: '',
    bathroomCount: '',
    isCommonArea: true,
    furnishedStatus: null,
    furnishingDetails: [
      'AC',
      'TV',
      'Fridge',
    ],
    isCommonArea1: 'true',
    isCommonArea2: 'false',
  },
  propertyArea: {
    totalArea: null,
    carpetArea: null,
    plotArea: null,
    availableFrom: null,
    possessionStatus: 'Under Construciton',
    transactionType: 'New Property',
    isOnMainRoad: 'No',
    isGatedColony: 'No',
  },
  propertyDetails: {
    propertyDealType: 'sell',
    propertyType: null,
    zipCode: null,
    country: null,
    state: '',
    city: '',
    landmark: '',
    address: '',
  },

})

const userData = ref('')

const currentStep = ref()
const refVForm = ref()
const isSnackbarVisible = ref(false)
const snacMsg = ref('')
const snackbarColor = ref('')

const ability = useAppAbility()
const router = useRouter()
const route = useRoute()


// const saveDataToLocalStorage = () => {
//   localStorage.setItem('currentStep', currentStep.value)
//   localStorage.setItem('propertyListingData', JSON.stringify(propertyListingData.value))
// }

// const loadDataFromLocalStorage = () => {
//   const savedStep = localStorage.getItem('currentStep')
//   const savedData = localStorage.getItem('propertyListingData')

//   if (savedStep !== null) {
//     currentStep.value = parseInt(savedStep)
//   }

//   if (savedData !== null) {
//     propertyListingData.value = JSON.parse(savedData)
//   }
// }

// watch(currentStep, saveDataToLocalStorage)
// watch(propertyListingData, saveDataToLocalStorage)

// onMounted(() => {
//   loadDataFromLocalStorage()
// })

// const clearLocalStorage = () => {
//   localStorage.removeItem('currentStep')
//   localStorage.removeItem('propertyListingData')
// }

// const saveStepData = async (currentStep, formData) => {
//   try {
//     const response = await axios.post(`/api/service-provider/save-step-data/?${userData.id}/`, {
//       current_step: currentStep,
//       form_data: formData,
//     })

//     console.log('Save response:', response.data)
//   } catch (error) {
//     console.error('Error saving step data:', error)
//   }
// }

// // // Call this function whenever a step is completed or when the user closes the tab
// saveStepData(currentStep.value, propertyListingData.value)


// const loadStepData = async () => {
//   try {
//     const response = await axios.get(`/api/service-provider/load-step-data/?${userData.id}`)
//     const { current_step, form_data } = response.data

//     currentStep.value = current_step
//     propertyListingData.value = form_data
//     console.log('Load response:', response.data)
//   } catch (error) {
//     console.error('Error loading step data:', error)
//   }
// }

// eslint-disable-next-line sonarjs/cognitive-complexity


const loadStepData = () => {
  const getLocalStorageData = JSON.parse(localStorage.getItem('userData'))

  if (getLocalStorageData.current_step == 4) {
    snacMsg.value = `Account was already created please login to continue.`
    snackbarColor.value = 'success'
    isSnackbarVisible.value = true

    // router.push({ name: 'serviceLogin' })

  }

  if ((getLocalStorageData.contact != null || getLocalStorageData.contact != '') && !getLocalStorageData.is_verified) {

    propertyListingData.value.step1.fullName = getLocalStorageData.fullname ? getLocalStorageData.fullname : ''
    propertyListingData.value.step1.email = getLocalStorageData.email ? getLocalStorageData.email : ''
    propertyListingData.value.step1.contact = getLocalStorageData.contact ? getLocalStorageData.contact : ''
    propertyListingData.value.step1.age = getLocalStorageData.age ? getLocalStorageData.age : ''
    propertyListingData.value.step1.gender = getLocalStorageData.gender ? getLocalStorageData.gender : ''
  }

  else if (getLocalStorageData.contact != '' && getLocalStorageData.is_verified) {

    propertyListingData.value.step1.fullName = getLocalStorageData.fullname ? getLocalStorageData.fullname : ''
    propertyListingData.value.step1.email = getLocalStorageData.email ? getLocalStorageData.email : ''
    propertyListingData.value.step1.contact = getLocalStorageData.contact ? getLocalStorageData.contact : ''
    propertyListingData.value.step1.age = getLocalStorageData.age ? getLocalStorageData.age : ''
    propertyListingData.value.step1.gender = getLocalStorageData.gender ? getLocalStorageData.gender : ''

    currentStep.value = getLocalStorageData.current_step

    // eslint-disable-next-line sonarjs/no-identical-conditions
  }
  else if ((getLocalStorageData.contact != null || getLocalStorageData.contact != '')
    && getLocalStorageData.is_verified && !getLocalStorageData.is_media_verified) {

    propertyListingData.value.step3.id_card_front = getLocalStorageData.id_card_front ? getLocalStorageData.id_card_front : ''
    propertyListingData.value.step3.id_card_back = getLocalStorageData.id_card_back ? getLocalStorageData.id_card_ : ''

    currentStep.value = getLocalStorageData.current_step
  } else if ((getLocalStorageData.contact != null || getLocalStorageData.contact != '')
    && getLocalStorageData.is_verified && getLocalStorageData.is_media_verified) {

    propertyListingData.value.step3.id_card_front = getLocalStorageData.id_card_front ? getLocalStorageData.id_card_front : ''
    propertyListingData.value.step3.id_card_back = getLocalStorageData.id_card_back ? getLocalStorageData.id_card_ : ''

    // eslint-disable-next-line sonarjs/no-identical-conditions
  } else if ((getLocalStorageData.contact != null || getLocalStorageData.contact != '')
    && getLocalStorageData.is_verified && getLocalStorageData.is_media_verified && !getLocalStorageData.is_organization_verified) {
    propertyListingData.value.step1.fullName = getLocalStorageData.fullname ? getLocalStorageData.fullname : ''
    propertyListingData.value.step1.email = getLocalStorageData.email ? getLocalStorageData.email : ''
    propertyListingData.value.step1.contact = getLocalStorageData.contact ? getLocalStorageData.contact : ''
    propertyListingData.value.step1.age = getLocalStorageData.age ? getLocalStorageData.age : ''
    propertyListingData.value.step1.gender = getLocalStorageData.gender ? getLocalStorageData.gender : ''

    propertyListingData.value.step3.id_card_front = getLocalStorageData.id_card_front ? getLocalStorageData.id_card_front : ''
    propertyListingData.value.step3.id_card_back = getLocalStorageData.id_card_back ? getLocalStorageData.id_card_ : ''

    propertyListingData.value.step4.organization_name = getLocalStorageData.organization_name ? getLocalStorageData.organization_name : ''
    propertyListingData.value.step4.organizationEmail = getLocalStorageData.organizationEmail ? getLocalStorageData.organizationEmail : ''
    propertyListingData.value.step4.business_registration_documents = getLocalStorageData.business_registration_documents ? getLocalStorageData.business_registration_documents : ''
    propertyListingData.value.step4.veterinary_licence_info = getLocalStorageData.veterinary_licence_info ? getLocalStorageData.veterinary_licence_info : ''
    propertyListingData.value.step4.additional_or_training_certificates = getLocalStorageData.additional_or_training_certificates ? getLocalStorageData.additional_or_training_certificates : ''
    propertyListingData.value.step4.services = getLocalStorageData.services ? getLocalStorageData.services : ''
    propertyListingData.value.step4.serviceOptions = getLocalStorageData.serviceOptions ? getLocalStorageData.business_registration_documents : ''
    propertyListingData.value.step4.address = getLocalStorageData.address ? getLocalStorageData.address : ''
    propertyListingData.value.step4.locationUrl = getLocalStorageData.locationUrl ? getLocalStorageData.locationUrl : ''
    propertyListingData.value.step4.pincode = getLocalStorageData.organizapincodetion_name ? getLocalStorageData.pincode : ''
    propertyListingData.value.step4.landmark = getLocalStorageData.landmark ? getLocalStorageData.landmark : ''
    propertyListingData.value.step4.city = getLocalStorageData.city ? getLocalStorageData.city : ''
    propertyListingData.value.step4.state = getLocalStorageData.state ? getLocalStorageData.state : ''

    currentStep.value = getLocalStorageData.current_step
  } else if ((getLocalStorageData.contact != null || getLocalStorageData.contact != '')
    && getLocalStorageData.is_verified && getLocalStorageData.is_media_verified && getLocalStorageData.is_organization_verified) {
    propertyListingData.value.step1.fullName = getLocalStorageData.fullname ? getLocalStorageData.fullname : ''
    propertyListingData.value.step1.email = getLocalStorageData.email ? getLocalStorageData.email : ''
    propertyListingData.value.step1.contact = getLocalStorageData.contact ? getLocalStorageData.contact : ''
    propertyListingData.value.step1.age = getLocalStorageData.age ? getLocalStorageData.age : ''
    propertyListingData.value.step1.gender = getLocalStorageData.gender ? getLocalStorageData.gender : ''

    propertyListingData.value.step3.id_card_front = getLocalStorageData.id_card_front ? getLocalStorageData.id_card_front : ''
    propertyListingData.value.step3.id_card_back = getLocalStorageData.id_card_back ? getLocalStorageData.id_card_ : ''



    propertyListingData.value.step4.organization_name = getLocalStorageData.organization_name ? getLocalStorageData.organization_name : ''
    propertyListingData.value.step4.organizationEmail = getLocalStorageData.organizationEmail ? getLocalStorageData.organizationEmail : ''
    propertyListingData.value.step4.business_registration_documents = getLocalStorageData.business_registration_documents ? getLocalStorageData.business_registration_documents : ''
    propertyListingData.value.step4.veterinary_licence_info = getLocalStorageData.veterinary_licence_info ? getLocalStorageData.veterinary_licence_info : ''
    propertyListingData.value.step4.additional_or_training_certificates = getLocalStorageData.additional_or_training_certificates ? getLocalStorageData.additional_or_training_certificates : ''
    propertyListingData.value.step4.services = getLocalStorageData.services ? getLocalStorageData.services : ''
    propertyListingData.value.step4.serviceOptions = getLocalStorageData.serviceOptions ? getLocalStorageData.business_registration_documents : ''
    propertyListingData.value.step4.address = getLocalStorageData.address ? getLocalStorageData.address : ''
    propertyListingData.value.step4.locationUrl = getLocalStorageData.locationUrl ? getLocalStorageData.locationUrl : ''
    propertyListingData.value.step4.pincode = getLocalStorageData.organizapincodetion_name ? getLocalStorageData.pincode : ''
    propertyListingData.value.step4.landmark = getLocalStorageData.landmark ? getLocalStorageData.landmark : ''
    propertyListingData.value.step4.city = getLocalStorageData.city ? getLocalStorageData.city : ''
    propertyListingData.value.step4.state = getLocalStorageData.state ? getLocalStorageData.state : ''

    currentStep.value = getLocalStorageData.current_step
  }
}

const fetchServices = async () => {
  try {
    const response = await axios.post('/api/auth/ServiceProvider/fetchAllServices/')
    if (response.status === 200) {
      propertyListingData.value.step4.serviceOptions = response.data.services
      loadStepData()

    }
  } catch (e) {
    console.error(e)
  }
}

onMounted(() => {
  fetchServices()
})

// const onSubmit = () => {const ability = useAppAbility()

//   refVForm.value?.validate().then(({ valid: isValid }) => {
//     if (isValid) {
//       // RegisterStep1()
//       console.log('VALID')
//       console.log('propertyListingData :>> ', propertyListingData.value)
//     }
//   })  
// }

const RegisterStep1 = async () => {
  await axios.post('/api/auth/ServiceProvider/register/', {
    fullname: propertyListingData.value.step1.fullName,
    email: propertyListingData.value.step1.email,
    contact: propertyListingData.value.step1.contact,
    age: propertyListingData.value.step1.age,
    gender: propertyListingData.value.step1.gender,

  }).then(r => {
    if (r.status == 201) {
      snacMsg.value = `Please check your Mobile, an OTP has been sent to ${propertyListingData.value.step1.contact}`
      snackbarColor.value = 'success'
      isSnackbarVisible.value = true

      setTimeout(() => {
        currentStep.value++

      }, 2000)

    } else if (r.status == 200) {
      snacMsg.value = `A new OTP has been sent to ${propertyListingData.value.step1.contact}, Please enter to verify`
      snackbarColor.value = 'success'
      isSnackbarVisible.value = true

      setTimeout(() => {
        currentStep.value++

      }, 2000)
    }


    return null
  }).catch(e => {
    console.error(e)

    // resendVisible.value=false
    if (e.response.status == 400) {
      snacMsg.value = `Error registering.sending the otp! Please try again.`
      snackbarColor.value = 'error'
      isSnackbarVisible.value = true
    }
  })

}

const verifyOTP = async () => {
  await axios.post('/api/auth/ServiceProvider/verifyOTP/', {
    contact: propertyListingData.value.step1.contact,
    otp: propertyListingData.value.step2.otp,
  }).then(r => {
    if (r.status === 200) {

      snacMsg.value = `${propertyListingData.value.step1.contact} Verifed successfully.`
      isSnackbarVisible.value = true
      snackbarColor.value = 'success'

      const { user, userAbilities } = r.data

      userData.value = user
      localStorage.setItem('userData', JSON.stringify(user))
      localStorage.setItem('userAbilities', JSON.stringify(userAbilities))
      ability.update(userAbilities)

      setTimeout(() => {
        currentStep.value++

      }, 2000)
    }

    return null
  }).catch(e => {
    console.error(e)

    // resendVisible.value=false
    if (e.response.status == 400) {
      snacMsg.value = `Invalid OTP! please enter a valid OTP.`
      snackbarColor.value = 'error'
      isSnackbarVisible.value = true
    }
  })
}

const uploadFiles = async () => {
  const localStorageUserData = JSON.parse(localStorage.getItem('userData'))

  const userId = localStorageUserData != "" ? localStorageUserData.id : userData.id

  // const userId = 'e5d21434-3ac5-4da3-9bfb-5551908d6175'
  const formData = new FormData()

  // Accessing the file directly from the proxy
  const idCardFrontFile = propertyListingData.value.step3.id_card_front[0]
  const idCardBackFile = propertyListingData.value.step3.id_card_back[0]

  formData.append("id_card_front", idCardFrontFile)
  formData.append("id_card_back", idCardBackFile)


  try {
    const response = await axios.post(`/api/auth/ServiceProvider/uploadMedia/?id=${userId}`, formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    })

    if (response.status === 200) {
      snacMsg.value = `Files uploaded successfully.`
      isSnackbarVisible.value = true
      snackbarColor.value = 'success'

      setTimeout(() => {
        currentStep.value++
      }, 2000)
    }
  } catch (error) {
    console.error(error)

    if (error.response && error.response.status === 400) {
      snacMsg.value = `Error uploading the file! Please try again.`
      snackbarColor.value = 'error'
      isSnackbarVisible.value = true
    }
  }
}

const BusinessInfo = async () => {
  const localStorageUserData = JSON.parse(localStorage.getItem('userData'))

  const userId = localStorageUserData ? localStorageUserData.id : userData.id // Ensure userData or localStorageUserData is defined properly


  const formData = new FormData()

  const businessDocs = propertyListingData.value.step4.business_registration_documents[0] // Assuming this is a file object
  const certificates = propertyListingData.value.step4.additional_or_training_certificates[0]

  formData.append("business_registration_documents", businessDocs)
  formData.append("additional_or_training_certificates", certificates)
  formData.append("organization_name", propertyListingData.value.step4.organization_name)

  // formData.append("organization_type", propertyListingData.value.step4.organization_type)
  formData.append("organizationEmail", propertyListingData.value.step4.organizationEmail)
  formData.append("veterinary_licence_info", propertyListingData.value.step4.veterinary_licence_info)
  formData.append("services", propertyListingData.value.step4.services)

  formData.append("serviceOptions", propertyListingData.value.step4.serviceOptions)
  formData.append("address", propertyListingData.value.step4.address)
  formData.append("locationUrl", propertyListingData.value.step4.locationUrl)
  formData.append("pincode", propertyListingData.value.step4.pincode)
  formData.append("landmark", propertyListingData.value.step4.landmark)
  formData.append("city", propertyListingData.value.step4.city)
  formData.append("state", propertyListingData.value.step4.state)


  try {
    const response = await axios.post(`/api/auth/ServiceProvider/updateBusinessInfo/?id=${userId}`, formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    })


    if (response.status === 200) {
      snacMsg.value = `Please set your account password in the next step.`
      snackbarColor.value = 'success'
      isSnackbarVisible.value = true

      setTimeout(() => {
        currentStep.value++

        // // Redirect to `to` query if exist or redirect to index ro  ute
        router.replace(route.query.to ? String(route.query.to) : '/')
      }, 2000)
    }
  } catch (error) {
    console.error(error)

    if (error.response && error.response.status === 400) {
      snacMsg.value = `Error saving the New User. Please try again later.`
      snackbarColor.value = 'error'
      isSnackbarVisible.value = true
    }
  }
}

// const setPassword = async () => {

//   const localStorageUserData = JSON.parse(localStorage.getItem('userData'))

//   const userId = localStorageUserData ? localStorageUserData.id : userData.id // Ensure userData or localStorageUserData is defined properly

//   console.log('userId:', userId)
//   console.log('userData:', userData)

//   try{
//     const response = await axios.post(`/api/auth/ServiceProvider/setAccountPassword/?id=${userId}`, {
//       // email: propertyListingData.value.step1.email,
//       password: propertyListingData.value.step5.password,
//     })

//     if (response.status === 200) {
//       localStorage.setItem('userData', JSON.stringify(response.data.user_data))

//       // snacMsg.value = `Welcome ${propertyListingData.value.step1.fullname}`
//       snacMsg.value = `Registration successfull.`
//       snackbarColor.value = 'success'
//       isSnackbarVisible.value = true


//       // router.push({ name: 'serviceLogin' })

//       // // Redirect to `to` query if exist or redirect to index ro  ute
//       router.replace(route.query.to ? String(route.query.to) : '/')

//     }
//   } catch(error) {
//     console.error(error)

//     if (error.response && error.response.status === 400) {
//       snacMsg.value = `Error saving the New User. Please try again later.`
//       snackbarColor.value = 'error'
//       isSnackbarVisible.value = true
//     }
//   }
// }

const nextStep = () => {
  refVForm.value?.validate().then(({ valid: isValid }) => {

    if (isValid && currentStep.value === 0) {
      // console.log('STEP 1 DATA:', propertyListingData.value.step1)
      // console.log('STEP 1 DATA:', propertyListingData.value.step1.age)
      RegisterStep1()
    } else if (isValid && currentStep.value === 1 && propertyListingData.value.step2.otp != "") {
      // console.log('second STEP')
      // console.log('second STEP', propertyListingData.value.step2)
      verifyOTP()
    } else if (isValid && currentStep.value === 2 && propertyListingData.value.step3.id_card_front != "") {
      // console.log('THIRD STEP')
      // console.log('THIRD STEP', propertyListingData.value.step3)
      uploadFiles()
    } else if (isValid && currentStep.value === 3 && propertyListingData.value.step4.business_registration_documents != "") {
      // console.log('fourth STEP')
      // console.log('fourth STEP', propertyListingData.value.step4)
      BusinessInfo()
    }

    // else if (isValid && currentStep.value === 4 && propertyListingData.value.step5.password != "") {
    //   console.log('fifth STEP')
    //   console.log('fifth STEP', propertyListingData.value.step5)
    //   setPassword()
    // }
  },
  )
}

const prevStep = () => {
  if (currentStep.value > 0) {
    currentStep.value--
  }
}
</script>

<template>
  <VCard no-gutters class="auth-wrapper bg-surface">
    <VRow no-gutters>
      <VCol cols="12" md="4" :class="$vuetify.display.smAndDown ? 'border-b' : 'border-e'">
        <VCardText>
          <AppStepper v-model:current-step="currentStep" :items="propertyListingSteps" direction="vertical"
            icon-size="24" class="stepper-icon-step-bg" />
        </VCardText>
      </VCol>

      <VCol cols="12" md="8">
        <VCardText>
          <VForm ref="refVForm">
            <VWindow v-model="currentStep" class="disable-tab-transition">
              <VWindowItem>
                <Step1 v-model:form-data="propertyListingData.step1" />
              </VWindowItem>

              <VWindowItem>
                <Step2 v-model:form-data="propertyListingData.step2" />
              </VWindowItem>

              <VWindowItem>
                <Step3 v-model:form-data="propertyListingData.step3" />
              </VWindowItem>

              <VWindowItem>
                <Step4 v-model:form-data="propertyListingData.step4" />
              </VWindowItem>

              <!--
                <VWindowItem>
                <Step5 v-model:form-data="propertyListingData.step5" />
                </VWindowItem>
              -->
            </VWindow>
          </VForm>

          <div class="d-flex justify-space-between mt-8">
            <VBtn color="secondary" variant="tonal" :disabled="currentStep === 0" @click="prevStep">
              <VIcon icon="tabler-arrow-left" start class="flip-in-rtl" />
              Previous
            </VBtn>

            <!--
              <VBtn
              v-if="propertyListingSteps.length - 1 === currentStep"
              color="success"
              append-icon="tabler-check"
              @click="onSubmit"
              >
              Submit
              </VBtn> 
            -->

            <VBtn type="submit" @click="nextStep">
              {{ currentStep === 1 ? 'Verify OTP' :
                currentStep === 2 ? 'Upload Files' :
                  currentStep === 3 ? 'Next' :
                    currentStep === 4 ? 'Submit' : 'Next'
              }}
              <VIcon icon="tabler-arrow-right" end class="flip-in-rtl" />
            </VBtn>
          </div>
        </VCardText>
      </VCol>
    </VRow>
  </VCard>

  <VSnackbar v-model="isSnackbarVisible" timeout="3000" :color="snackbarColor">
    <div class="text-center">
      {{ snacMsg }}
    </div>
  </VSnackbar>
</template>

<route lang="yaml">
    meta:
      layout: blank
      action: read
      subject: Auth
      redirectIfLoggedIn: true
    </route>

<style lang="scss">
.v-card--variant-elevated {
  margin: 3%
}
</style>