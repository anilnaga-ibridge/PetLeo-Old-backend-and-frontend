<script setup>
// This is for the "individual user_role plan-purchase"

import { fetchAllPlansWithRolesAndPermissions } from '@/apiServices/StaticServices/api'
import Profile from '@/pages/serviceProvider/dashboards/profile.vue'
import appConfig from '@/services/appConfig'
import safeBoxWithGoldenCoin from '@images/misc/3d-safe-box-with-golden-dollar-coins.png'
import spaceRocket from '@images/misc/3d-space-rocket-with-smoke.png'
import dollarCoinPiggyBank from '@images/misc/dollar-coins-flying-pink-piggy-bank.png'

import BoardingImage from '../../assets/petlioPlansImages/animal-shelter.png'
import DaycareImage from '../../assets/petlioPlansImages/daycare1.png'
import GroomingImage from '../../assets/petlioPlansImages/grooming.png'
import PetSitterImage from '../../assets/petlioPlansImages/adoption.png'
import PetStoreImage from '../../assets/petlioPlansImages/pet-shop.png'
import TrainingImage from '../../assets/petlioPlansImages/trainer.png'
import VeterinaryImage from '../../assets/petlioPlansImages/medical.png'
import WalkingImage from '../../assets/petlioPlansImages/leaves.png'
import axios from 'axios'

const props = defineProps({
  title: { type: String, required: false },
  xs: { type: [Number, String], required: false },
  sm: { type: [Number, String], required: false },
  md: { type: [String, Number], required: false },
  lg: { type: [String, Number], required: false },
  xl: { type: [String, Number], required: false },
})

const annualMonthlyPlanPriceToggler = ref(true)
const pricingPlans = ref([])
const selectedPlans = ref([])
const snacMsg = ref('')
const isSnackbarVisible = ref(false)
const snackbarColor = ref('success')
const loadingStates = ref({})
const CompnayLogos = [dollarCoinPiggyBank, safeBoxWithGoldenCoin, spaceRocket]
const IndividuaLogos = [BoardingImage, DaycareImage, GroomingImage, PetSitterImage, PetStoreImage, TrainingImage, VeterinaryImage, WalkingImage]
const isProfileDialogueVisible = ref(false)
const features = ref([])

const handleResponseError = (error) => {
  console.error(error)
  snacMsg.value = error.response?.data?.error || 'An error occurred'
  isSnackbarVisible.value = true
  snackbarColor.value = 'error'
}

const handleResponseSuccess = (response) => {
  const successMessage = response.data?.message || 'Operation completed successfully.'
  snacMsg.value = successMessage
  isSnackbarVisible.value = true
  snackbarColor.value = 'success'
}

const FetchAllPlans = async (data) => {
  console.log('new-data:', data);
  try {
    const response = await fetchAllPlansWithRolesAndPermissions(appConfig.user_role, data)
    if (response.status === 200) {
      features.value = response.data.plans
      pricingPlans.value = features.value.map((plan, index) => ({
        name: plan.title,
        tagLine: plan.sub_title,
        logo: plan.role === 'individual'
          ? IndividuaLogos[index % IndividuaLogos.length]
          : CompnayLogos[index % CompnayLogos.length],
        monthlyPrice: plan.monthlyPrice,
        yearlyPrice: plan.yearlyPrice,
        isPopular: false,
        current: plan.current,
        features: plan.features,
        planId: plan.plan_id,
        role: plan.role,
      }))
    }
  } catch (error) {
    handleResponseError(error)
  }
}

FetchAllPlans()

const handlePlanClick = (plan) => {
  if (appConfig.user_role === 'individual') {
    const index = selectedPlans.value.findIndex(p => p.planId === plan.planId)
    if (index > -1) {
      selectedPlans.value.splice(index, 1)
    } else {
      selectedPlans.value.push(plan)
    }
  } else {
    purchaseMultiplePlans(plan)
  }
}

let accessToken;
const rawToken = localStorage.getItem('accessToken');
if (!rawToken) {
    throw new Error('No access token found');
}

// Parse token (handle cases where it's stored as JSON string)
try {
    accessToken = JSON.parse(rawToken);
} catch (e) {
    accessToken = rawToken; // If it's not JSON, use directly
}

const purchaseMultiplePlans = async () => {
  console.log('newAppPricing-file');
  
const user_Data = JSON.parse(localStorage.getItem('userData'))

  try {
    const planIds = selectedPlans.value.map(plan => plan.planId)
  console.log('planIds', planIds);
  

    const response = await axios.post(
      `/api/auth/ServiceProvider/purchase/Plan/?userId=${appConfig.USER_ID}`,
      {
        planIds,              // backend expects planIds: []
        planPayment: true,    // or false, based on your flow
        user_Data,
      },
      {
        headers: {
          Authorization: `Bearer ${accessToken}`,
          "Content-Type": "application/json"
        }
      }
    )
    if (response.status === 200 || response.status === 201) {
      handleResponseSuccess(response)
      setTimeout(() => window.location.reload(), 1000)
    } else {
      handleResponseError(response)
    }

  } catch (error) {
    handleResponseError(error)
  } finally {
    selectedPlans.value.forEach(plan => {
      loadingStates.value[plan.planId] = false
    })
  }
}

const totalPrice = computed(() => {
  return selectedPlans.value.reduce((acc, plan) => {
    const price = annualMonthlyPlanPriceToggler.value
      ? Number(plan.yearlyPrice)
      : Number(plan.monthlyPrice)
    return acc + price
  }, 0)
})

// function purchaseSelectedPlans() {
//   console.log("Purchasing:", selectedPlans.value)
// }

</script>

<template>
<section>
  <div v-if="isProfileDialogueVisible">
    <Profile v-model:isDrawerOpen="isProfileDialogueVisible" />
  </div>

  <div class="text-center">
    <h4 class="text-h2 pricing-title mb-4">
      {{ props.title || 'Pricing Plans' }}
    </h4>
    <p class="mb-0">All plans include 40+ advanced tools and features to boost your product.</p>
    <p>Choose the best plan to fit your needs.</p>
  </div>

  <div class="d-flex align-center justify-center mx-auto my-10">
    <VLabel for="pricing-plan-toggle" class="me-2">Monthly</VLabel>
    <div class="position-relative">
      <VSwitch id="pricing-plan-toggle" v-model="annualMonthlyPlanPriceToggler" label="Annual" />
      <div class="save-upto-chip position-absolute align-center d-none d-md-flex gap-1">
        <VIcon icon="tabler-corner-left-down" class="flip-in-rtl" />
        <VChip label color="primary">Save up to 10%</VChip>
      </div>
    </div>
  </div>

  <VRow>
    <!-- Left Section: Pricing Plans (cols-8) -->
    <VCol cols="9">
       <VRow>
        <VCol v-for="plan in pricingPlans" :key="plan.planId" cols="12">
          <VCard @click="handlePlanClick(plan)" flat border :class="plan.isPopular ? 'border-primary border-opacity-100' : ''">
            <VRow style="align-items: center !important;">
              <VCardActions class="ml-3">
              <VCheckbox v-if="appConfig.user_role === 'individual'"
                :label="selectedPlans.includes(plan) ? 'Selected' : 'Select Plan'" color="success"
                :model-value="selectedPlans.includes(plan)" />
              <VBtn v-else block :color="plan.current ? 'success' : 'primary'"
                :variant="plan.isPopular ? 'elevated' : 'tonal'" :disabled="plan.current">
                <VProgressCircular v-if="loadingStates[plan.planId]" indeterminate color="white" size="20" />
                <span v-else>
                  {{ plan.current ? 'Your Current Plan' : 'Upgrade' }}
                </span>
              </VBtn>
            </VCardActions>

              <VCardText class="text-center">
                <VImg :height="50" :src="plan.logo" class="mx-auto mb-5" />
                <h5 class="text-h5 mb-2">{{ plan.name }}</h5>
                <p class="mb-0">{{ plan.tagLine }}</p>
              </VCardText>

              <VCardText class="position-relative text-center mt-5">
                <div class="d-flex justify-center align-center">
                  <sup class="text-sm font-weight-medium me-1">$</sup>
                  <h1 class="text-5xl font-weight-medium text-primary">
                    <!-- {{ annualMonthlyPlanPriceToggler ? Math.floor(Number(plan.yearlyPrice) / 12) : plan.monthlyPrice }} -->
                    {{ annualMonthlyPlanPriceToggler ? plan.yearlyPrice : plan.monthlyPrice }}
                  </h1>
                  <sub class="text-sm font-weight-medium ms-1 mt-4"> {{ annualMonthlyPlanPriceToggler ? '/year' :
                    '/month' }}</sub>
                </div>
                <span v-show="annualMonthlyPlanPriceToggler"
                  class="position-absolute text-caption font-weight-medium mt-1" style="inset-inline: 0 !important;">
                  {{ plan.yearlyPrice === 0 ? 'free' : `USD ${plan.yearlyPrice}/Year` }}
                </span>
              </VCardText>
            </VRow>

            <!-- <VCardActions>
              <VBtn
                @click="handlePlanClick(plan)"
                block
                :color="plan.current ? 'success' : selectedPlans.includes(plan) ? 'info' : 'primary'"
                :variant="plan.isPopular ? 'elevated' : 'tonal'"
                :disabled="plan.current"
              >
                <VProgressCircular
                  v-if="loadingStates[plan.planId]"
                  indeterminate
                  color="white"
                  size="20"
                />
                <span v-else>
                  {{
                    plan.current
                      ? 'Your Current Plan'
                      : appConfig.user_role === 'individual'
                        ? selectedPlans.includes(plan) ? 'Selected' : 'Select'
                        : 'Upgrade'
                  }}
                </span>
              </VBtn>
            </VCardActions> -->
          
          </VCard>
        </VCol>
      </VRow>
    </VCol>

    <!-- Right Section: Static Sidebar (cols-4) -->
    <VCol cols="3">
      <VCard flat border class="border-primary border-opacity-100">
        <VCardText class="text-center">
          <h4 class="text-h5 font-weight-medium mb-4">Selected Plans</h4>

          <!-- Loop through selected plans -->
          <div v-for="(plan, index) in selectedPlans" :key="plan.planId"
            class="d-flex justify-space-between align-center mb-3">
            <div class="text-left">
              <div class="font-weight-medium">{{ plan.name }}</div>
              <div class="text-caption text-disabled">
                {{ annualMonthlyPlanPriceToggler ? 'Yearly' : 'Monthly' }}
              </div>
            </div>
            <div class="text-right font-weight-medium">
              ${{ annualMonthlyPlanPriceToggler ? plan.yearlyPrice : plan.monthlyPrice }}
            </div>
            <!-- <VDivider v-if="index !== selectedPlans.length - 1" class="my-3" /> -->
          </div>
        </VCardText>

        <!-- Total Price -->
        <VDivider class="" />
        <VCardText class="d-flex justify-space-between align-center font-weight-bold text-h6">
          <span>Total</span>
          <span>
            ${{ totalPrice }}
          </span>
        </VCardText>

        <!-- Purchase Button -->
        <VCardActions class="px-4 pb-4">
          <VBtn block color="primary" @click="purchaseMultiplePlans">
            Purchase
          </VBtn>
        </VCardActions>
      </VCard>
    </VCol>

  </VRow>

  <!-- <div v-if="appConfig.user_role === 'individual' && selectedPlans.length" class="text-center mt-8">
    <VBtn color="primary" @click="purchaseMultiplePlans">
      Confirm & Purchase Selected Plans
    </VBtn>
  </div> -->

  <VSnackbar v-model="isSnackbarVisible" timeout="1000" :color="snackbarColor" location="bottom start"
    transition="scroll-y-reverse-transition">
    <div class="text-center">{{ snacMsg }}</div>
    <template #actions>
      <VBtn style="background-color: aliceblue !important;" color="primary" @click="isSnackbarVisible = false">
        Close
      </VBtn>
    </template>
  </VSnackbar>
</section>
</template>

<style lang="scss" scoped>
.card-list {
  --v-card-list-gap: 0.75rem;
}

.save-upto-chip {
  inset-block-start: -1.5rem;
  inset-inline-end: -7rem;
}
</style>
