<script setup>
import { useTheme } from 'vuetify'
import Profile from '@/pages/serviceProvider/dashboards/profile.vue'
import AppPricing from '@/views/serviceProvider/AppPricing.vue'
import appConfig from '@/services/appConfig';
import axios from 'axios';
import NewAppPricing from '@/pages/serviceProvider/newAppPricing.vue';
import { FindAndFetchUserPlans } from '@/apiServices/plans/api'

const vuetifyTheme = useTheme()
const currentTheme = vuetifyTheme.current.value.colors
const isPurchasePlanAlertVisible = ref(false)
const isIncompleteUserProfileAlertVisible = ref(false)
const isProfileDialogueVisible = ref(false)
const is_services_chosen = ref(false)
const selectedCountry = ref('')
const isDialogVisible = ref(false)

const snacMsg = ref('')
const isSnackbarVisible = ref(false)
const snackbarColor = ref('success')

const userData = JSON.parse(localStorage.getItem('userData'))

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

// const checkUserhasPlan = async () => {
//   try {
//     // let accessToken;
//     // if (appConfig.user_role != 'superAdmin') {
//     // // Get token from storage
//     // const rawToken = localStorage.getItem('accessToken');

//     // if (!rawToken) {
//     //   throw new Error('No access token found');
//     // }

//     // // Parse token (handle cases where it's stored as JSON string)
//     // try {
//     //   accessToken = JSON.parse(rawToken);

//     // } catch (e) {
//     //   accessToken = rawToken; // If it's not JSON, use directly
//     // }
//     // }

//     // Prepare request data
//     const requestData = {
//       userId: appConfig.USER_ID
//     };
//     console.log('requestData', requestData);


//     // Make the request
//     const response = await axios.post(
//       '/api/auth/ServiceProvider/find/UserPlan/',
//       requestData, // Send data in body
//       // {
//       //   headers: {
//       //     'Authorization': `Bearer ${accessToken}`,
//       //     'Content-Type': 'application/json'
//       //   }
//       // }
//     );

//     // Handle response
//     isPurchasePlanAlertVisible.value = !(response.status === 200 && response.data?.has_plan);
//     return response.data;
//   } catch (error) {
//     if (error.response?.status === 401) {
//       // Token is invalid/expired - try to refresh
//       try {
//         const newToken = await refreshToken();
//         if (newToken) {
//           // Retry with new token
//           return checkUserhasPlan();
//         }
//       } catch (refreshError) {
//         console.error('Token refresh failed:', refreshError);
//         // Redirect to login
//         window.location.href = '/login';
//         return;
//       }
//     }

//     console.error('Error checking user plan:', error);
//     isPurchasePlanAlertVisible.value = true;
//     throw error;
//   }
// };

// // Add this token refresh function
// const refreshToken = async () => {
//   try {
//     const refreshToken = localStorage.getItem('refreshToken');
//     if (!refreshToken) throw new Error('No refresh token');

//     const response = await axios.post('/api/auth/token/refresh/', {
//       refresh: refreshToken
//     });

//     const newAccessToken = response.data.access;
//     localStorage.setItem('accessToken', JSON.stringify(newAccessToken));
//     return newAccessToken;
//   } catch (error) {
//     console.error('Token refresh failed:', error);
//     // Clear invalid tokens
//     localStorage.removeItem('accessToken');
//     localStorage.removeItem('refreshToken');
//     throw error;
//   }
// };


const checkUserhasPlan = async () => {
  // const accessToken = JSON.parse(localStorage.getItem('accessToken'))
  try {
    const response = await FindAndFetchUserPlans(appConfig.USER_ID)
    if (response.status === 201) {

      isPurchasePlanAlertVisible.value = true;
    }
    if (response.status === 200) {
      isPurchasePlanAlertVisible.value = false;

    }
  } catch (error) {
    handleResponseError(error)
    console.log(error);
    isPurchasePlanAlertVisible.value = true
  }

}

const checkForIncompleteUserProfile = () => {
  if (userData) {

    const IsIncmpleteUserProfile = userData.is_allFields_verified

    if ( IsIncmpleteUserProfile != undefined &&  !IsIncmpleteUserProfile) {   
      isIncompleteUserProfileAlertVisible.value = true;
    } else {

      isIncompleteUserProfileAlertVisible.value = false;
      checkUserhasPlan()

    }
  }
}

const rolebaseddashboard = () => {
  if (userData.user_role.toLowerCase() == 'company' || 'individual') {
    checkForIncompleteUserProfile()
  }
}
rolebaseddashboard()

// checkUserhasPlan()
const alertMethod = () => {
  // Close the dialog if it's open
  if (isProfileDialogueVisible.value) {
    isProfileDialogueVisible.value = false;
    setTimeout(() => {
      isProfileDialogueVisible.value = true;
    }, 0);
  } else {
    isProfileDialogueVisible.value = true;
  }
}

// checkForIncompleteUserProfile
watch(isProfileDialogueVisible, (newValue, oldValue) => {
  if (!newValue == oldValue) {
    checkForIncompleteUserProfile();
  }
})

const chooseServicesDialogue = async () => {
  is_services_chosen.value = true;
  isDialogVisible.value = false;
}
</script>

<template>
  <section>
    <div v-if="isIncompleteUserProfileAlertVisible">
      <VAlert variant="tonal" color="error" class="text-center mb-5">
        Complete the Registration Process to avail more new Features. Click continue now!🎁🎁
        <VCol cols="12">
          <VRow class="styleBtn" style="padding: 0 0 0 525px !important;">
            <VBtn @click="alertMethod" class="mt-3" type="submit">Continue</VBtn>
          </VRow>
        </VCol>
      </VAlert>
    </div>

    <div>
      <VDialog v-model="isPurchasePlanAlertVisible" persistent max-width="1200">
        <DialogCloseBtn color="error" @click="isPurchasePlanAlertVisible = false" />
        <VCard>
          <VCardTitle class="text-h6"></VCardTitle>
          <VCardText>
            <!-- 👉 App Pricing components -->
            <VRow>
              <VCol cols="12" sm="8" md="12" lg="10" class="mx-auto">
                <AppPricing md="4" v-if="userData.user_role === 'company'" />
                <NewAppPricing md="4" v-if="userData.user_role === 'individual'" />
              </VCol>
            </VRow>
          </VCardText>
          <VCardActions>
            <VSpacer />
            <!-- <VBtn color="primary" @click="alertMethod">Continue</VBtn> -->
          </VCardActions>
        </VCard>
      </VDialog>
    </div>

    <VDialog v-if="!is_services_chosen" v-model="isDialogVisible" scrollable max-width="350">
      <!-- Dialog Activator -->
      <!-- <template #activator="{ props }">
        <VBtn v-bind="props">
          Open Dialog
        </VBtn>
      </template> -->

      <!-- Dialog close btn -->
      <DialogCloseBtn @click="isDialogVisible = !isDialogVisible" />

      <!-- Dialog Content -->
      <VCard>
        <VCardItem class="pb-5">
          <VCardTitle>Select Services</VCardTitle>
        </VCardItem>

        <VDivider />
        <VCardText style="block-size: 300px !important;">
          <VRadioGroup v-model="selectedCountry" :inline="false">
            <VRadio v-for="country in countryList" :key="country.label" :label="country.label" :value="country.value"
              color="primary" />
          </VRadioGroup>
        </VCardText>

        <VDivider />

        <VCardText class="d-flex justify-end flex-wrap gap-3 pt-5">
          <!-- <VBtn color="secondary" variant="tonal" @click="isDialogVisible = false">
            Close
          </VBtn> -->
          <VBtn @click="chooseServicesDialogue">
            Save
          </VBtn>
        </VCardText>
      </VCard>
    </VDialog>

    <div>
      <Profile v-if="isProfileDialogueVisible" v-model:isDrawerOpen="isProfileDialogueVisible" />
    </div>
  </section>
  <VSnackbar v-model="isSnackbarVisible" timeout="1000" :color="snackbarColor" location="bottom start"
    transition="scroll-y-reverse-transition">
    <div class="text-center">
      {{ snacMsg }}
    </div>
    <template #actions>
      <VBtn style="background-color: aliceblue !important;" color="primary" @click="isSnackbarVisible = false">
        Close
      </VBtn>
    </template>
  </VSnackbar>
</template>

<style lang="scss">
@use "@core/scss/template/libs/apex-chart.scss";
</style>