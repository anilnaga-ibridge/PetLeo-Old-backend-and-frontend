<script setup>
import BusinessHours from '@/pages/settings/BusinessHours.vue';
import Commission from '@/pages/settings/Commission.vue';
import GroomingHoursConfig from '@/pages/settings/GroomingHoursConfig.vue';
import TrainingHoursConfig from '@/pages/settings/TrainingHoursConfig.vue';
import appConfig from '@/services/appConfig';
import axios from '@axios';
import { requiredValidator } from '@validators';
import { ref } from 'vue';

const currentTab = ref(0);
const subTabIndex = ref(0);

// Sample data for sub-tabs
const subTabs = ['Boarding Form', 'Daycare Form', 'Additional Services', 'Pricing Configuration'];

// Form data and validation states
const bookingConfig = ref()
const petDaycareAmount = ref(bookingConfig.value ? bookingConfig.value.petDaycareAmount : '');
const petBoardingAmount = ref(bookingConfig.value ? bookingConfig.value.petBoardingAmount : '');

const isSnackbarVisible = ref(false);
const snackbarColor = ref('success');
const snacMsg = ref('');
const isUpdate = ref(false);


const userId = appConfig.USER_ID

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

// Get token from storage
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

const fetchBookingConfig = async () => {
    try {
        const response = await axios.post(`/api/auth/Settings/BookingConfig/fetch/?userId=${userId}`,
            {},
            {
                headers: {
                    Authorization: `Bearer ${accessToken}`,
                    "Content-Type": "application/json"
                }
            }
        )
        if (response.status === 200) {
            bookingConfig.value = response.data;

            petDaycareAmount.value = response.data.petDaycareAmountPerDay || '';  // Use empty string if null
            petBoardingAmount.value = response.data.petBoardingAmountPerDay || '';
        }
    } catch (error) {
        console.log(error);
        handleResponseError(error);
    }
}

watch(fetchBookingConfig, (oldvalue, newvalue) => {
    if (oldvalue != newvalue) {
        return newvalue;
    }

})

const onSubmit = async () => {
    if (!bookingConfig.value) {
        console.error('Booking configuration not loaded yet.');
        return;  // Exit if bookingConfig is not loaded
    }
    const configId = bookingConfig.value.id

    try {
        const response = await axios.post(`/api/auth/Settings/BookingConfig/update/?id=${configId}&userId=${userId}`, {
            petDaycareAmountPerDay: petDaycareAmount.value,
            petBoardingAmountPerDay: petBoardingAmount.value,
        },
            {
                headers: {
                    Authorization: `Bearer ${accessToken}`,
                    "Content-Type": "application/json"
                }
            }
        )
        if (response.status === 200) {
            handleResponseSuccess(response)
            await fetchBookingConfig()
        }
    } catch (error) {
        console.error(error);
        handleResponseError(error)
    }
};
</script>

<template>
    <section>
        <div>
            <VCard>
                <VImg src="/src/assets/images/pages/user-profile-header-bg.png" min-height="125" max-height="250"
                    cover />
                <VCardText class="d-flex align-bottom flex-sm-row flex-column justify-center gap-x-5">
                    <!-- <div class="d-flex">
                <VCard class="user-profile-avatar">

                    <h1>jjj</h1>
                </VCard>
            </div> -->
                    <div class="d-flex gap-6">
                        <VCard class="user-profile-avatar">
                            <!-- Main tabs (Booking Configuration, Additional Details) -->
                            <div>
                                <VTabs v-model="currentTab" direction="vertical" class="v-tabs-pill"
                                    style="margin: 10px !important;">
                                    <VTab>
                                        <VIcon start icon="tabler-coin-rupee-filled" />
                                        Booking Configuration
                                        <!-- <VIcon start icon="tabler-circle-arrow-right-filled" /> -->
                                    </VTab>

                                    <VTab>
                                        <VIcon start icon="tabler-clock-filled" />
                                        Business Hours
                                        <!-- <VIcon start icon="tabler-circle-arrow-right-filled" /> -->
                                    </VTab>

                                    <VTab>
                                        <VIcon start icon="tabler-clock-filled" />
                                        Grooming Business Hours
                                    </VTab>

                                    <VTab>
                                        <VIcon start icon="tabler-clock-filled" />
                                        Training Business Hours
                                    </VTab>

                                    <VTab>
                                        <VIcon start icon="tabler-clock-filled" />
                                        Commission
                                    </VTab>
                                </VTabs>
                            </div>
                        </VCard>

                        <VCard class="user-profile-avatar rightSideCardSettings">
                            <VCardText>
                                <!-- Main tab content controlled by currentTab -->
                                <VWindow v-model="currentTab">
                                    <!-- Booking Configuration Tab -->
                                    <VWindowItem style="width: 745px !important;" :value="0">
                                        <!-- Sub-tabs for Booking Configuration -->
                                        <VTabs v-model="subTabIndex" class="v-tabs-sub">
                                            <VTab v-for="(tab, index) in subTabs" :key="index" :value="index">
                                                {{ tab }}
                                            </VTab>
                                        </VTabs>

                                        <!-- VWindow for sub-tab content -->
                                        <VWindow v-model="subTabIndex">
                                            <VWindowItem v-for="(tab, index) in subTabs" :key="index" :value="index">
                                                <VCard flat>
                                                    <VCardText>
                                                        <!--👉sub-tab Boarding Form -->
                                                        <template v-if="index === 0">
                                                            <VForm ref="refForm" v-model="isFormValid"
                                                                @submit.prevent="onSubmit">
                                                                <VRow>
                                                                    <VCol cols="6">
                                                                        <AppTextField v-model="petBoardingAmount"
                                                                            :value="petBoardingAmount"
                                                                            :rules="[requiredValidator]"
                                                                            label="Pet Boarding Amount (₹)" />
                                                                    </VCol>
                                                                    <VCol cols="6">
                                                                        <AppTextField v-model="petDaycareAmount"
                                                                            :value="petDaycareAmount"
                                                                            :rules="[requiredValidator]"
                                                                            label="Pet Daycare Amount (₹)" />
                                                                    </VCol>
                                                                </VRow>
                                                                <VRow>
                                                                    <VCol cols="12">
                                                                        <VBtn type="submit" class="me-3">
                                                                            {{ isUpdate ? 'Update' : 'Submit' }}
                                                                        </VBtn>
                                                                        <!-- <VBtn type="reset" variant="tonal" color="secondary"
                                                        @click="closeNavigationDrawer">
                                                        Cancel
                                                    </VBtn> -->
                                                                    </VCol>
                                                                </VRow>

                                                            </VForm>
                                                        </template>

                                                        <!--👉Sub-tab Boarding Form -->
                                                        <template v-if="index === 1">
                                                            <VForm ref="refForm" v-model="isFormValid"
                                                                @submit.prevent="onSubmit">
                                                                <VCol cols="12">
                                                                    <AppTextField v-model="petBoardingAmount"
                                                                        :value="petBoardingAmount"
                                                                        :rules="[requiredValidator]"
                                                                        label="Pet Daycare Amount (₹)" />
                                                                </VCol>
                                                                <VCol cols="12">
                                                                    <VBtn type="submit" class="me-3">
                                                                        {{ isUpdate ? 'Update' : 'Submit' }}
                                                                    </VBtn>
                                                                    <VBtn type="reset" variant="tonal" color="secondary"
                                                                        @click="closeNavigationDrawer">
                                                                        Cancel
                                                                    </VBtn>
                                                                </VCol>
                                                            </VForm>
                                                        </template>
                                                    </VCardText>
                                                </VCard>
                                            </VWindowItem>
                                        </VWindow>
                                    </VWindowItem>

                                    <!--👉 Business Hours window -->
                                    <VWindowItem style="width: 745px !important;" :value="1">
                                        <BusinessHours />
                                    </VWindowItem>

                                    <!--👉 Grooming Hours Configuration window -->
                                    <VWindowItem style="width: 745px !important;" :value="2">
                                        <GroomingHoursConfig />
                                    </VWindowItem>

                                    <!--👉 Training Hours Configuration window -->
                                    <VWindowItem style="width: 745px !important;" :value="3">
                                        <TrainingHoursConfig />
                                    </VWindowItem>

                                    <VWindowItem style="width: 745px !important;" :value="4">
                                        <Commission />
                                    </VWindowItem>

                                </VWindow>
                            </VCardText>
                        </VCard>
                    </div>
                </VCardText>
            </VCard>
            <VSnackbar v-model="isSnackbarVisible" timeout="3000" :color="snackbarColor" location="bottom start"
                transition="scroll-y-reverse-transition">
                <div>
                    {{ snacMsg }}
                </div>
                <template #actions>
                    <VBtn style="background-color: aliceblue !important;" color="primary"
                        @click="isSnackbarVisible = false">
                        Close
                    </VBtn>
                </template>
            </VSnackbar>
        </div>

    </section>

</template>


<style lang="scss">
.user-profile-avatar {
    border: 5px solid rgb(var(--v-theme-surface)) !important;
    background-color: rgb(var(--v-theme-surface)) !important;
    inset-block-start: -3rem;

    .v-img__img {
        border-radius: 0.125rem !important;
    }
}

.rightSideCardSettings {
    height: 400px !important;
    overflow: overlay !important;
}
</style>