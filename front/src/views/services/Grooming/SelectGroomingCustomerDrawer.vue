<script setup>
import { requiredValidator } from '@/@core/utils/validators'
import { fetchAllCustomers } from '@/apiServices/Customer&Pets/api'
import { createNewGroomingBooking, fetchAllGroomers, fetchAllGroomingServices } from '@/apiServices/Grooming/api'
import appConfig from '@/services/appConfig'
import axios from '@axios'
import {
    avatarText
} from '@core/utils/formatters'
import { ref, watch, watchEffect } from 'vue'
import { PerfectScrollbar } from 'vue3-perfect-scrollbar'
import AddNewCustomerDialog from '../AddNewCustomerDialog.vue'
import AddNewPetDialog from '../AddNewPetDialog.vue'
import dayjs from 'dayjs'

const props = defineProps({
    isDrawerOpen: {
        type: Boolean,
        required: true,
    },
    userData: {
        required: true,
        type: String,
    },
    userId: {
        required: true,
        type: String
    }
})

const emit = defineEmits([
    'update:isDrawerOpen',
    'userData',
    'userId'
])

const snacMsg = ref('')
const isSnackbarVisible = ref(false)
const snackbarColor = ref('success')
const isFormValid = ref(false)
const refForm = ref()
const userData = ref();
const isUpdate = ref(false)
const SelectedCustomer = ref('')
const selectedCustomerId = ref();
const customerItems = ref([])
const groomerDataList = ref([]);
const groomingServiceDataList = ref([])
const groomingCategoryDataList = ref([])
const selectedCustomerData = ref([])
const thisDataForAddPetForCustomer_data = ref('')
const pets = ref([]);
const filteredPets = computed(() => {
    return selectedCustomerData.value ? selectedCustomerData.value.pets : [];
});

userData.value = JSON.parse(localStorage.getItem('userData'));


const handleResponseError = (error) => {
    console.error(error)
    const status = error.response?.data?.status
    snacMsg.value = error.response?.data?.error || 'An error occurred'
    isSnackbarVisible.value = true
    snackbarColor.value = 'error'
}

const checkEdit = () => {
    if (props.userData != null) {
        isUpdate.value = true;
    }
}

checkEdit()

const isAddNewCustomerDrawerVisible = ref(false)
const isAddNewPetDrawerVisible = ref(false)

// 👉 drawer close
const closeNavigationDrawer = () => {
    emit('update:isDrawerOpen', false)
    nextTick(() => {
        refForm.value?.reset()
        refForm.value?.resetValidation()
    })
}

const handleDrawerModelValueUpdate = val => {
    emit('update:isDrawerOpen', val)
}

const fetchAllCustomersDataList = async () => {
    try {
        const response = await fetchAllCustomers(props.userId);
        if (response.status === 200) {

            // Map the response data to include fullName for display
            customerItems.value = response.data.owners;
        }
    } catch (error) {
        console.error(error);
        handleResponseError(error)
    }
};

const fetchAllGroomerList = async () => {
    try {
        const response = await fetchAllGroomers(props.userId);
        if (response.status === 200) {
            // Map the response data to include fullName for display
            groomerDataList.value = response.data.groomers;

        }
    } catch (error) {
        console.error(error);
        handleResponseError(error)
    }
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

const fetchAllGroomingCategoryList = async () => {
    try {
        const response = await axios.post(`/api/auth/Service/Grooming/Category/fetchAll/`, {},
            {
                headers: {
                    Authorization: `Bearer ${accessToken}`,
                    'Content-Type': 'application/json'
                }
            }
        )
        if (response.status === 200) {
            // Map the response data to include fullName for display
            groomingCategoryDataList.value = response.data.categories;

        }
    } catch (error) {
        console.error(error);
        handleResponseError(error)
    }
}

const fetchAllGroomingServiceList = async () => {
    try {
        const response = await fetchAllGroomingServices(props.userId)
        if (response.status === 200) {
            // Map the response data to include fullName for display
            groomingServiceDataList.value = response.data.facilities;
        }
    } catch (error) {
        console.error(error);
        handleResponseError(error)
    }
}

//on mount api calls
fetchAllCustomersDataList();
fetchAllGroomerList();
fetchAllGroomingCategoryList();
fetchAllGroomingServiceList();

watchEffect([fetchAllGroomingCategoryList(), fetchAllGroomingServiceList()])


const addNewCustomer = () => {
    // closeNavigationDrawer();
    isAddNewCustomerDrawerVisible.value = true;
}
const addNewPet = () => {
    // closeNavigationDrawer();
    thisDataForAddPetForCustomer_data.value = selectedCustomerData.value;
    isAddNewCustomerDrawerVisible.value = false;
    selectedCustomerData.value = '';
    SelectedCustomer.value = '';
    isAddNewPetDrawerVisible.value = true;
}
watch(SelectedCustomer, (newCustomer) => {
    if (newCustomer) {
        selectedCustomerId.value = newCustomer;
        fetchSelectedCustomerData();
    }
})

watch((isAddNewCustomerDrawerVisible), (newValue, oldValue) => {
    fetchAllCustomersDataList()
    fetchSelectedCustomerData() // This will call if user add pet from here also

})

watch((isAddNewPetDrawerVisible), (newValue, oldValue) => {
    fetchAllCustomersDataList()
    fetchSelectedCustomerData() // This will call if user add pet from here also

})

const handleDelete = () => {

    selectedCustomerId.value = '';
    selectedCustomerData.value = '';
    SelectedCustomer.value = '';
}

const bookingForm = ref({
    customerId: '',
    groomerId: '',
    petId: '',
    groomingServiceFacility: '',
    groomingCategory: '',
    bookingDate: Date,
    bookingTime: TimeRanges,
    booking_start: dayjs().format('YYYY-MM-DD HH:mm'), // ✅ Native Date object
    booking_end: dayjs().add(1, 'hour').format('YYYY-MM-DD HH:mm'), // ✅ One hour later
    price: '',
    paymentStatus: 'Pending',
    addtionalInfo: '',
    fullName: '',
    email: '',
    contact: '',
    status: 'Pending',
});

const fetchSelectedCustomerData = () => {
    if (selectedCustomerId.value) {
        selectedCustomerData.value = customerItems.value.find(item => item.id === selectedCustomerId.value);
        // mapping data
        bookingForm.value.customerId = selectedCustomerData.value.id;
        bookingForm.value.fullName = selectedCustomerData.value.fullName;
        bookingForm.value.email = selectedCustomerData.value.email;
        bookingForm.value.contact = selectedCustomerData.value.contact;
    }
}

const onSubmit = async () => {
    refForm.value?.validate().then(async ({ valid }) => {
        if (valid) {
            try {
                const response = await axios.post(`/api/auth/Service/Grooming/Booking/add/`, bookingForm.value,
                    {
                        headers: {
                            Authorization: `Bearer ${accessToken}`,
                            'Content-Type': 'application/json'
                        }
                    }
                );
                if (response.status === 201) {
                    handleDelete(); //clears stored user data
                    closeNavigationDrawer();
                }
            } catch (error) {
                console.error(error);
                handleResponseError(error)
            }
        }
    });
};

watch([selectedCustomerData, groomerDataList, groomingServiceDataList], ([customer, groomers, facilities]) => {
    const pets = customer?.pets || []

    if (pets.length > 0 && !bookingForm.value.petId) {
        bookingForm.value.petId = pets[0].id
    }

    if (groomers.length > 0 && !bookingForm.value.groomerId) {
        bookingForm.value.groomerId = groomers[0].id
    }

    if (facilities.length > 0 && !bookingForm.value.groomingServiceFacility) {
        bookingForm.value.groomingServiceFacility = facilities[0].id

    }
})
</script>

<template>
    <section>
        <VNavigationDrawer persistent location="end" class="scrollable-content"
            :class="SelectedCustomer != null || SelectedCustomer != undefined ? 'selectedCustomer' : 'selectCustomer'"
            :model-value="props.isDrawerOpen" @update:model-value="handleDrawerModelValueUpdate"
            style="max-width: 60% !important;">
            <!-- 👉 Title -->

            <AppDrawerHeaderSection title="Create Grooming Booking" @cancel="closeNavigationDrawer"
                :showDelete="SelectedCustomer !== ''" @delete="handleDelete" />

            <PerfectScrollbar :options="{ wheelPropagation: false }">
                <VCard flat>
                    <VCardText>
                        <VBtn class="mb-3" v-if="!SelectedCustomer" prepend-icon="tabler-plus" @click="addNewCustomer">
                            Add New
                        </VBtn>

                        <div v-if="!SelectedCustomer">
                            <AppSelect v-model="SelectedCustomer" :items="customerItems" item-title="fullName"
                                item-value="id" label="Select Customer" :rules=[requiredValidator] />
                        </div>

                        <div v-if="selectedCustomerData != ''">
                            <!-- 👉 Form -->
                            <VForm ref="refForm" v-if="SelectedCustomer" v-model="isFormValid"
                                @submit.prevent="onSubmit">
                                <VRow>
                                    <VCol cols="12">
                                        <VCardText class="text-center">
                                            <!-- 👉 Avatar -->
                                            <VAvatar rounded :size="100">
                                                <!-- <VImg v-if="props.userData.avatar" :src="props.userData.avatar" /> -->
                                                <span class="text-5xl font-weight-medium">
                                                    {{ avatarText(bookingForm.fullName) }}
                                                </span>
                                            </VAvatar>

                                            <!-- 👉 User fullName -->
                                            <h6 class="text-h4 mt-4">
                                                {{ bookingForm.fullName }}
                                            </h6>

                                            <!-- 👉 Role chip -->
                                            <VChip size="small" class="text-capitalize mt-3">
                                                {{ 'Admin' }}
                                            </VChip>
                                        </VCardText>
                                    </VCol>

                                    <VCol cols="6">
                                        <AppTextField label="Phone" v-model="bookingForm.contact" readonly />
                                    </VCol>

                                    <VCol cols="6">
                                        <AppTextField label="Email" v-model="bookingForm.email" readonly />
                                    </VCol>

                                    <VCol cols="6" style="position: relative !important;">
                                        <div
                                            style="display: flex !important; align-items: center !important; margin-bottom: 8px !important;">
                                            <label style="margin-right: 8px !important;">Choose Pet</label>
                                        </div>
                                        <div style="position: absolute !important; top: -20px !important; right: 0 !important;"
                                            prepend-icon="tabler-plus">

                                            <span icon="tabler-plus" @click="addNewPet" color="primary"
                                                text-color="white" outlined small class="marginStyle">
                                                <VIcon icon="tabler-plus"></VIcon>
                                                Add pet
                                            </span>
                                        </div>
                                        <AppSelect v-model="bookingForm.petId" :items="filteredPets"
                                            item-title="petName" item-value="id" label=""
                                            :rules="[requiredValidator]" />
                                    </VCol>

                                    <VCol cols="3">
                                        <AppDateTimePicker v-model="bookingForm.booking_start" label="Booking From"
                                            :config="{ enableTime: true, dateFormat: 'Y-m-d H:i', minDate: new Date() }" />
                                    </VCol>

                                    <VCol cols="3">
                                        <AppDateTimePicker v-model="bookingForm.booking_end" label="Booking To"
                                            :config="{ enableTime: true, dateFormat: 'Y-m-d H:i', minDate: new Date() }" />
                                    </VCol>

                                    <VCol cols="6">
                                        <AppSelect v-model="bookingForm.groomingServiceFacility"
                                            :items="groomingServiceDataList" item-title="serviceName" item-value="id"
                                            label="Grooming Service" :rules="[requiredValidator]" />
                                    </VCol>

                                    <VCol cols="6">
                                        <AppSelect v-model="bookingForm.groomerId" :items="groomerDataList"
                                            item-title="fullName" item-value="id" label="Select Groomer"
                                            :rules=[requiredValidator] />
                                    </VCol>

                                    <VCol cols="12">
                                        <AppTextarea rows="2" v-model="bookingForm.addtionalInfo"
                                            label="Additional Information" />
                                    </VCol>

                                    <VCol cols="12" v-model="price">
                                        <div class="totalAmount">
                                            Total Amount | {{ ' $0.00($0.00 tax included) ' }}
                                        </div>
                                    </VCol>

                                    <VSpacer />

                                    <div class="layout-footer">
                                        <div class="footer-content-container">
                                            <!-- 👉 Submit and Cancel -->
                                            <VCol cols="12" class="styleBtns">
                                                <VBtn type="submit" class="me-3">
                                                    Submit
                                                </VBtn>
                                                <VBtn type="reset" variant="tonal" color="secondary"
                                                    @click="closeNavigationDrawer">
                                                    Cancel
                                                </VBtn>
                                            </VCol>
                                        </div>
                                    </div>
                                </VRow>
                            </VForm>
                        </div>
                    </VCardText>
                </VCard>
            </PerfectScrollbar>
        </VNavigationDrawer>

        <AddNewCustomerDialog v-model:isAddUserDrawerOpen="isAddNewCustomerDrawerVisible" :userId="props.userId" />

        <AddNewPetDialog v-if="isAddNewPetDrawerVisible && thisDataForAddPetForCustomer_data !== ''"
            v-model:isNewPetDrawerOpen="isAddNewPetDrawerVisible" :customerData="thisDataForAddPetForCustomer_data"
            :userId="props.userId" />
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
    </section>

</template>


<style lang="css">
.styleBtns {
    margin-left: -26px !important;
}

.removePaddingchips {
    padding: 0;
}

.selectCustomer {
    width: 35% !important;
}

.selectedCustomer {
    width: 60% !important;

}

.totalAmount {
    height: 40px;
    background-color: rgb(170, 168, 168);
    justify-content: center;
    display: flex;
    align-items: center;
}

.marginStyle {
    margin: 25px;
    line-height: 90px;
    color: #7367f0;
    cursor: pointer;
}
</style>