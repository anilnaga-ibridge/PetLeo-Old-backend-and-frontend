<script setup>
import {
    requiredValidator
} from '@validators'
import axios from 'axios'
import { ref } from 'vue'
import { PerfectScrollbar } from 'vue3-perfect-scrollbar'

const props = defineProps({
    isDrawerOpen: {
        type: Boolean,
        required: true,
    },
    userData: {
        required: true,
        type: String
    }
})

const emit = defineEmits([
    'update:isDrawerOpen',
    'userData',
])

const isFormValid = ref(false)
const refForm = ref()
const userData = ref();
const isUpdate = ref(false)
const customerName = ref(props.userData ? props.userData.customerName : '')
const id = ref(props.userData ? props.userData.id : '')
const petName = ref(props.userData ? props.userData.petName : '')
const dropOffDate = ref(props.userData ? props.userData.dropOffDate : '')
const dropOffTime = ref(props.userData ? props.userData.dropOffTime : '')
const pickupTime = ref(props.userData ? props.userData.pickupTime : '')
const pickupDate = ref(props.userData ? props.userData.pickupDate : '')
const price = ref(props.userData ? props.userData.price : '')
const boarder = ref(props.userData ? props.userData.boarder : '')
const updatedAt = ref(props.userData ? props.userData.updatedAt : '')
const paymentStatus = ref(props.userData ? props.userData.paymentStatus : '')
const status = ref(props.userData ? props.userData.status : false)
const dropAndPickupAddresses = ref(props.userData ? props.userData.dropAndPickupAddresses : '')

const snacMsg = ref('')
const isSnackbarVisible = ref(false)
const snackbarColor = ref('success')

userData.value = JSON.parse(localStorage.getItem('userData'));


const checkEdit = () => {
    if (props.userData != null) {
        isUpdate.value = true;
    }
}

checkEdit()

const handleResponseError = (error) => {
    console.error(error)
    const status = error.response?.data?.status
    snacMsg.value = error.response?.data?.error || 'An error occurred'
    isSnackbarVisible.value = true
    snackbarColor.value = 'error'
}

// 👉 drawer close
const closeNavigationDrawer = () => {
    emit('update:isDrawerOpen', false)
    nextTick(() => {
        refForm.value?.reset()
        refForm.value?.resetValidation()
    })
}


const onSubmit = async () => {
    refForm.value?.validate().then(async ({ valid }) => {
        if (valid) {
            emit('userData', {

            })

            if (!isUpdate.value) {
                await axios.post('/api/auth/Service/Boarding/Booking/add/', {
                    customer: customerId.value,
                    boarder: boarderId.value,
                    pet: petId.value,
                    additionalFacility: additionalFacilityId.value,
                    dropOffDate: dropOffDate.value,
                    dropOffTime: dropOffTime.value,
                    pickupDate: pickupDate.value,
                    pickupTime: pickupTime.value,
                    dropAndPickupAddresses: dropAndPickupAddresses.value,
                    status: status.value,
                    price: price.value,
                    updatedAt: updatedAt.value,
                }, 
            // {
            //     headers: {
            //         // Authorization: `Bearer ${accessToken}`,
            //         "Content-Type": "application/json"
            //     }
            // }
            ).then((response) => {
                    if (response.status === 201) {
                        // const localfacilityData = response.data
                        // localStorage.setItem('facilityData', JSON.stringify(localfacilityData))

                    }
                }).catch((e) => {
                    console.error(e);
                    handleResponseError();
                })
                emit('update:isDrawerOpen', false)
                nextTick(() => {
                    refForm.value?.reset()
                    refForm.value?.resetValidation()
                })
            } else {
                await onUpdateServiceFacility()
            }
        }
    })
}

const handleDrawerModelValueUpdate = val => {
    emit('update:isDrawerOpen', val)
}
</script>

<template>
    <section>
        <VNavigationDrawer persistent :width="400" location="end" class="scrollable-content"
            :model-value="props.isDrawerOpen" @update:model-value="handleDrawerModelValueUpdate">
            <!-- 👉 Title -->
            <AppDrawerHeaderSection title="Create Service Facility" @cancel="closeNavigationDrawer" />

            <PerfectScrollbar :options="{ wheelPropagation: false }">
                <VCard flat>
                    <VCardText>
                        <!-- 👉 Form -->
                        <VForm ref="refForm" v-model="isFormValid" @submit.prevent="onSubmit">
                            <VRow>
                                <!-- 👉 ID -->
                                <VCol cols="12">
                                    <AppTextField v-model="id" :rules="[requiredValidator]" label="ID" />
                                </VCol>
                                <!-- 👉 Name -->
                                <VCol cols="12">
                                    <AppTextField v-model="customerName" :rules="[requiredValidator]"
                                        label="Customer Name" />
                                </VCol>

                                <!-- 👉 Pet Name -->
                                <VCol cols="12">
                                    <AppTextarea v-model="petName" label="Pet Name" />
                                </VCol>

                                <!-- 👉 Pet Detail -->
                                <VCol cols="12">
                                    <AppTextarea v-model="petDetail" label="Pet Detail" />
                                </VCol>

                                <!-- 👉 Description -->
                                <VCol cols="12">
                                    <AppTextarea v-model="dropOffDate" label="Drop off Date & Time" />
                                </VCol>

                                <!-- 👉 Description -->
                                <VCol cols="12">
                                    <AppTextarea v-model="pickupDate" label="Pickup Date & Time" />
                                </VCol>

                                <!-- 👉 Description -->
                                <VCol cols="12">
                                    <AppTextarea v-model="price" label="Price" />
                                </VCol>

                                <!-- 👉 Description -->
                                <VCol cols="12">
                                    <AppTextarea v-model="boarder" label="Boarder" />
                                </VCol>

                                <!-- 👉 Description -->
                                <VCol cols="12">
                                    <AppTextarea v-model="updatedAt" label="Updated At" />
                                </VCol>

                                <!-- 👉 Status -->
                                <VCol cols="12">
                                    <VSwitch v-model="status" label="Status" />
                                </VCol>

                                <!-- 👉 Description -->
                                <VCol cols="12">
                                    <AppTextarea v-model="paymentStatus" label="Payment Status" />
                                </VCol>

                                <!-- 👉 Submit and Cancel -->
                                <VCol cols="12">
                                    <VBtn type="submit" class="me-3">
                                        {{ isUpdate ? 'Update' : 'Submit' }}
                                    </VBtn>
                                    <VBtn type="reset" variant="tonal" color="secondary" @click="closeNavigationDrawer">
                                        Cancel
                                    </VBtn>
                                </VCol>
                            </VRow>
                        </VForm>
                    </VCardText>
                </VCard>
            </PerfectScrollbar>
        </VNavigationDrawer>
        <VSnackbar v-model="isSnackbarVisible" timeout="1000" :color="snackbarColor" location="bottom start"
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
