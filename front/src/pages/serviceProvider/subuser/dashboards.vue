<script setup>
import UserInfoFT from '@/components/UserInfoFT.vue'
import appConfig from '@/services/appConfig'
import AnalyticsEarningReportsWeeklyOverview from '@/views/dashboards/analytics/AnalyticsEarningReportsWeeklyOverview.vue'
import AnalyticsMonthlyCampaignState from '@/views/dashboards/analytics/AnalyticsMonthlyCampaignState.vue'
import AnalyticsProjectTable from '@/views/dashboards/analytics/AnalyticsProjectTable.vue'
import AnalyticsSalesByCountries from '@/views/dashboards/analytics/AnalyticsSalesByCountries.vue'
import AnalyticsSalesOverview from '@/views/dashboards/analytics/AnalyticsSalesOverview.vue'
import AnalyticsSourceVisits from '@/views/dashboards/analytics/AnalyticsSourceVisits.vue'
import AnalyticsSupportTracker from '@/views/dashboards/analytics/AnalyticsSupportTracker.vue'
import AnalyticsTotalEarning from '@/views/dashboards/analytics/AnalyticsTotalEarning.vue'
import AnalyticsWebsiteAnalytics from '@/views/dashboards/analytics/AnalyticsWebsiteAnalytics.vue'
import { useTheme } from 'vuetify'
// import Profile from './profile.vue'
// import UserProfileAndPlanChecking from '@/views/serviceProvider/UserProfileAndPlanChecking.vue'

const vuetifyTheme = useTheme()
const currentTheme = vuetifyTheme.current.value.colors
const isPurchasePlanAlertVisible = ref(false)
const isIncompleteUserProfileAlertVisible = ref(false)
const isProfileDialogueVisible = ref(false)
const services = ref([])
const serviceItems = ref([])
const is_services_chosen = ref(false)
const selectedCountry = ref('')
const isDialogVisible = ref(false)

const statisticsVertical = {
  title: 'Revenue Generated',
  color: 'success',
  icon: 'tabler-credit-card',
  stats: '97.5k',
  height: 97,
  series: [{
    data: [
      300,
      350,
      330,
      380,
      340,
      400,
      380,
    ],
  }],
  chartOptions: {
    chart: {
      height: 110,
      type: 'area',
      parentHeightOffset: 0,
      toolbar: { show: false },
      sparkline: { enabled: true },
    },
    tooltip: { enabled: false },
    markers: {
      colors: 'transparent',
      strokeColors: 'transparent',
    },
    grid: { show: false },
    colors: [currentTheme.success],
    fill: {
      type: 'gradient',
      gradient: {
        shadeIntensity: 0.8,
        opacityFrom: 0.6,
        opacityTo: 0.1,
      },
    },
    dataLabels: { enabled: false },
    stroke: {
      width: 2,
      curve: 'smooth',
    },
    xaxis: {
      show: true,
      lines: { show: false },
      labels: { show: false },
      stroke: { width: 0 },
      axisBorder: { show: false },
    },
    yaxis: {
      stroke: { width: 0 },
      show: false,
    },
  },
}

// const userData = ref(JSON.parse(localStorage.getItem('userData')));

// const handleUserDataUpdate = (updatedData) => {
//     userData.value = updatedData;
// };
// console.log('userData', userData);


// const checkUserhasPlan = () => { 
//   if (userData.value && userData.value.currentPlan == null ) {
//     // const IsNotPurchasedPlan = userData.value.is_allFields_verified

//     if ( userData.value.currentPlan == null) {
//       isPurchasePlanAlertVisible.value = true;
      
//     } else {
//       isPurchasePlanAlertVisible.value = false;
//     }
//   }
// }

// const checkForIncompleteUserProfile = () => {
//   if (userData.value) {
//     const IsIncmpleteUserProfile = userData.value.is_allFields_verified

//     if (!IsIncmpleteUserProfile) {
//       isIncompleteUserProfileAlertVisible.value = true;
//     } else {
//       isIncompleteUserProfileAlertVisible.value = false;
      
//     checkUserhasPlan()

//     }
//   }
// }

// const rolebaseddashboard = () => {
//   if (userData.value.user_role.toLowerCase() == 'company' || userData.value.user_role.toLowerCase() == 'individual') {
//     checkForIncompleteUserProfile()
//   }
// }
// rolebaseddashboard()

// // checkUserhasPlan()

// const alertMethod = () => {
//   // Close the dialog if it's open
//   if (isProfileDialogueVisible.value) {
//     isProfileDialogueVisible.value = false;
//     setTimeout(() => {
//       isProfileDialogueVisible.value = true;
//     }, 0);
//   } else {
//     isProfileDialogueVisible.value = true;
//   }
// }



// // const fetchAllRolesForDropDown = async () => {
// //   try {
// //     const response = await fetchAllMainServicesList()
// //     if (response.status === 200) {
// //       serviceItems.value = response.data
// //     }
// //   } catch (error) {
// //     console.log(error);

// //   }
// // }

// // watchEffect(fetchAllRolesForDropDown()) 


// const chooseServicesDialogue = async () => {
//   is_services_chosen.value = true;
//   isDialogVisible.value = false;
// }
</script>

<template>
  <section>
    <!-- <div v-if="isIncompleteUserProfileAlertVisible">
      <VAlert variant="tonal" color="error" class="text-center mb-5">
        Complete the Registration Process to avail more new Features. Click continue now!🎁🎁
        <VCol cols="12">
          <VRow class="styleBtn" style="padding: 0 0 0 525px;">
            <VBtn @click="alertMethod" class="mt-3" type="submit">Continue</VBtn>
          </VRow>
        </VCol>
      </VAlert>
    </div> -->

            <!-- <UserProfileAndPlanChecking md="4" /> -->


    <!-- <div>
    <VDialog v-model="isIncompleteUserProfileAlertVisible"  max-width="500">
      <VCard>
        <VCardTitle class="text-h6">Complete Registration</VCardTitle>
        <VCardText>
          Please complete the registration process to avail more new features. Click continue now!
        </VCardText>
        <VCardActions>
          <VSpacer />
          <VBtn color="primary" @click="alertMethod">Continue</VBtn>
        </VCardActions>
      </VCard>
    </VDialog>
  </div> -->

  <!-- <div>
    <VDialog v-model="isPurchasePlanAlertVisible" persistent>
      <VCard>
        <VCardTitle class="text-h6"></VCardTitle>
        <VCardText>
      <VRow>
        <VCol
          cols="12"
          sm="8"
          md="12"
          lg="10"
          class="mx-auto"
        >
        <AppPricing md="4" />
        </VCol>
      </VRow>
        </VCardText>
        <VCardActions>
          <VSpacer />
        </VCardActions>
      </VCard>
    </VDialog>
  </div> -->

    <VRow class="match-height">
      <!-- 👉 Website analytics -->
      <VCol cols="12" md="6">
        <AnalyticsWebsiteAnalytics />
      </VCol>

      <!-- 👉 Sales Overview -->
      <VCol cols="12" md="3" sm="6">
        <AnalyticsSalesOverview />
      </VCol>

      <!-- 👉 Statistics Vertical -->
      <VCol cols="12" md="3" sm="6">
        <CardStatisticsVertical v-bind="statisticsVertical" />
      </VCol>

      <!-- 👉 Earning Reports Weekly Overview -->
      <VCol cols="12" md="6">
        <AnalyticsEarningReportsWeeklyOverview />
      </VCol>

      <!-- 👉 Support Tracker -->
      <VCol cols="12" md="6">
        <AnalyticsSupportTracker />
      </VCol>

      <!-- 👉 Sales by Countries -->
      <VCol cols="12" sm="6" lg="4">
        <AnalyticsSalesByCountries />
      </VCol>

      <!-- 👉 Total Earning -->
      <VCol cols="12" sm="6" lg="4">
        <AnalyticsTotalEarning />
      </VCol>

      <!-- 👉 Monthly Campaign State -->
      <VCol cols="12" sm="6" lg="4">
        <AnalyticsMonthlyCampaignState />
      </VCol>

      <!-- 👉 Source Visits -->
      <VCol cols="12" sm="6" lg="4">
        <AnalyticsSourceVisits />
      </VCol>

      <!-- 👉 Project Table -->
      <VCol cols="12" lg="8">
        <AnalyticsProjectTable />
      </VCol>
    </VRow>
    <!-- <VDialog v-model="isUserFirstTime" max-width="600" persistent="true">
      <VCard>
        <UserInfoFT class="mt-6 mb-6" />
      </VCard>
    </VDialog> -->

    <!-- <VDialog v-if="!is_services_chosen" v-model="isDialogVisible" scrollable max-width="350"> -->
      <!-- Dialog Activator -->
      <!-- <template #activator="{ props }">
        <VBtn v-bind="props">
          Open Dialog
        </VBtn>
      </template> -->

      <!-- Dialog close -->
      <!-- <DialogCloseBtn @click="isDialogVisible = !isDialogVisible" /> -->

      <!-- Dialog Content -->
      <!-- <VCard>
        <VCardItem class="pb-5">
          <VCardTitle>Select Services</VCardTitle>
        </VCardItem>

        <VDivider />
        <VCardText style="block-size: 300px;">
          <VRadioGroup v-model="selectedCountry" :inline="false">
            <VRadio v-for="country in countryList" :key="country.label" :label="country.label" :value="country.value"
              color="primary" />
          </VRadioGroup>
        </VCardText>

        <VDivider />

        <VCardText class="d-flex justify-end flex-wrap gap-3 pt-5">
          <VBtn @click="chooseServicesDialogue">
            Save
          </VBtn>
        </VCardText>
      </VCard>
    </VDialog> -->

    <!-- <div v-if="isProfileDialogueVisible"> -->
      <!-- <Profile v-model:isDrawerOpen="isProfileDialogueVisible" @updateUserData="handleUserDataUpdate"/> -->
    <!-- </div> -->
  </section>
</template>

<style lang="scss">
@use "@core/scss/template/libs/apex-chart.scss";
</style>