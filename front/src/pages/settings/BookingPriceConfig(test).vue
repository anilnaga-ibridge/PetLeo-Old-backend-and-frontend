<script setup>
//not used this file yet
import appConfig from '@/services/appConfig';
import axios from '@axios';
import { ref } from 'vue';
import { useRoute } from 'vue-router';

const isSnackbarVisible = ref(false);
const snackbarColor = ref('success');
const snacMsg = ref('');
const isUpdate = ref(false);
const subTabIndex = ref(0);
const route = useRoute()

const subTabs = ['Boarding Form', 'Daycare Form', 'Additional Services', 'Pricing Configuration'];

const bookingConfig = ref({
    id: 1,
    petDaycareAmount: 399,
    petBoardingAmount: 399
})
// const petDaycareAmount = ref(bookingConfig.value ? bookingConfig.value.petDaycareAmount : null);
// const petBoardingAmount = ref(bookingConfig.value ? bookingConfig.value.petBoardingAmount : null);


const handleResponseError = (error) => {
    console.error(error)
    const status = error.response?.data?.status
    snacMsg.value = error.response?.data?.error || 'An error occurred'
    isSnackbarVisible.value = true
    snackbarColor.value = 'error'
}

// const fetchBookingConfig = async () => {
//     try {
//         const response = await axios.post(`/api/auth/Settings/BookingConfig/fetch/?userId=${route.query.userId ?? appConfig.USER_ID}`)

//         if (response.status === 200) {
//             // bookingConfig.value = response.data;

//             // bookingConfig.petDaycareAmount.value = response.data.petDaycareAmountPerDay || '';  // Use empty string if null
//             // bookingConfig.petBoardingAmount.value = response.data.petBoardingAmountPerDay || '';
//         }
//     } catch (error) {
//         console.log(error);
//         handleResponseError(error);
//     }
// }

// watch(fetchBookingConfig, (oldvalue, newvalue) => {
//     if (oldvalue != newvalue) {

//         return newvalue;
//     }

// })
// fetchBookingConfig()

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


const onSubmit = async () => {
    if (!bookingConfig.value) {
        console.error('Booking configuration not loaded yet.');
        return;  // Exit if bookingConfig is not loaded
    }
    const configId = bookingConfig.value.id
    try {
        const response = await axios.post(`/api/auth/Settings/BookingConfig/update/?id=${configId}&userId=${route.query.userId ?? appConfig.USER_ID}`, {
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
        if (response.status === 201) {
            snackbarColor.value = 'success'
            snacMsg.value = 'Daycare form submitted successfully!';
            isSnackbarVisible.value = true;
            // await fetchBookingConfig()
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
            <VTabs v-model="subTabIndex" class="v-tabs-sub">
                <VTab v-for="(tab, index) in subTabs" :key="index" :value="index">
                    {{ tab }}
                </VTab>
            </VTabs>
        </div>
        <div>
            <VCard flat>
                <VCardText>
                    <!--👉sub-tab Boarding Form -->
                    <template v-if="index === 0">
                        <VForm ref="refForm" v-model="isFormValid" @submit.prevent="onSubmit">
                            <VRow>
                                <VCol cols="6">
                                    <AppTextField v-model="petBoardingAmount" :value="petBoardingAmount"
                                        :rules="[requiredValidator]" label="Pet Boarding Amount (₹)" />
                                </VCol>
                                <VCol cols="6">
                                    <AppTextField v-model="petDaycareAmount" :value="petDaycareAmount"
                                        :rules="[requiredValidator]" label="Pet Daycare Amount (₹)" />
                                </VCol>
                            </VRow>
                            <VRow>
                                <VCol cols="12">
                                    <VBtn type="submit" class="me-3">
                                        {{ isUpdate ? 'Update' : 'Submit' }}
                                    </VBtn>
                                </VCol>
                            </VRow>

                        </VForm>
                    </template>

                    <!--👉Sub-tab Boarding Form -->
                    <template v-if="index === 1">
                        <VForm ref="refForm" v-model="isFormValid" @submit.prevent="onSubmit">
                            <VCol cols="12">
                                <AppTextField v-model="petBoardingAmount" :value="petBoardingAmount"
                                    :rules="[requiredValidator]" label="Pet Daycare Amount (₹)" />
                            </VCol>
                            <VCol cols="12">
                                <VBtn type="submit" class="me-3">
                                    {{ isUpdate ? 'Update' : 'Submit' }}
                                </VBtn>
                                <VBtn type="reset" variant="tonal" color="secondary" @click="closeNavigationDrawer">
                                    Cancel
                                </VBtn>
                            </VCol>
                        </VForm>
                    </template>
                </VCardText>
            </VCard>
        </div>
    </section>

</template>