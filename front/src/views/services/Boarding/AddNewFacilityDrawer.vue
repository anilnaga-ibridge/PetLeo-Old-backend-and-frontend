<script setup>
import appConfig from '@/services/appConfig';
import {
    requiredValidator
} from '@validators';
import axios from 'axios';
import { PerfectScrollbar } from 'vue3-perfect-scrollbar';

const props = defineProps({
    isDrawerOpen: {
        type: Boolean,
        required: true,
    },
    facilityData: {
        required: true,
        type: String
    },
    userId: {
        required: true,
        type: String
    }
})

const emit = defineEmits([
    'update:isDrawerOpen',
    'facilityData',
    'userId',
])

const isFormValid = ref(false)
const refForm = ref()
const facilityData = ref();
const isUpdate = ref(false)
const name = ref(props.facilityData ? props.facilityData.name : '')
const description = ref(props.facilityData ? props.facilityData.description : '')
const status = ref(props.facilityData ? props.facilityData.status : false)

const snacMsg = ref('')
const isSnackbarVisible = ref(false)
const snackbarColor = ref('success')

facilityData.value = JSON.parse(localStorage.getItem('facilityData'));


const checkEdit = () => {
    if (props.facilityData != null) {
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

const handleResponseSuccess = (response) => {
    // Extract the success message from the response if available
    const successMessage = response.data?.message || 'Operation completed successfully.';

    // Update the snackbar message with the success message
    snacMsg.value = successMessage;
    isSnackbarVisible.value = true;  // Show the snackbar
    snackbarColor.value = 'success';  // Set the snackbar to display success styling
}

// 👉 drawer close
const closeNavigationDrawer = () => {
    emit('update:isDrawerOpen', false)
    nextTick(() => {
        refForm.value?.reset()
        refForm.value?.resetValidation()
    })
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


const onSubmit = async () => {
    refForm.value?.validate().then(async ({ valid }) => {
        if (valid) {
            emit('facilityData', {
                name: name.value,
                description: description.value,
                status: status.value,
            })

            if (!isUpdate.value) {
                await axios.post(`/api/auth/Service/BoardingServiceFacility/add/?userId=${props.userId}`, {
                    name: name.value,
                    description: description.value,
                    status: status.value,
                    // createdBy: facilityData.value != null || facilityData.value != '' || facilityData.value != undefined ? facilityData.value.email : 'Not Found',
                },
                    {
                        headers: {
                            'Authorization': `Bearer ${accessToken}`,
                            'Content-Type': 'application/json'
                        }
                    }
                ).then((response) => {
                    if (response.status === 201) {
                        handleResponseSuccess(response)
                        // const localfacilityData = response.data
                        // localStorage.setItem('facilityData', JSON.stringify(localfacilityData))

                    }
                }).catch((e) => {
                    console.error(e);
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

const onUpdateServiceFacility = async () => {
    try {
        const response = await axios.post(`/api/auth/Service/BoardingServiceFacility/update/?facilityId=${props.facilityData.id}`, {
            name: name.value,
            description: description.value,
            status: status.value,
        },
            {
                headers: {
                    'Authorization': `Bearer ${accessToken}`,
                    'Content-Type': 'application/json'
                }
            }
        )
        if (response.status === 200) {
            handleResponseSuccess(response)
            isUpdate.value = false
            closeNavigationDrawer()
        }
    } catch (error) {
        handleResponseError(error)
    }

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
                                <!-- 👉 Name -->
                                <VCol cols="12">
                                    <AppTextField v-model="name" :rules="[requiredValidator]" label="Name" />
                                </VCol>

                                <!-- 👉 Description -->
                                <VCol cols="12">
                                    <AppTextarea v-model="description" label="Description" />
                                </VCol>

                                <!-- 👉 Status -->
                                <VCol cols="12">
                                    <VSwitch v-model="status" label="Status" />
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
