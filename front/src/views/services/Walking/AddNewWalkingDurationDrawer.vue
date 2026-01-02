<script setup>
import { requiredValidator } from '@/@core/utils/validators';
import appConfig from '@/services/appConfig';
import axios from 'axios';
import { PerfectScrollbar } from 'vue3-perfect-scrollbar';

const props = defineProps({
    isDrawerOpen: {
        type: Boolean,
        required: true,
    },
    durationData: {
        required: true,
        type: String,
        default: () => ({}),
    },
    userId: {
        required: true,
        type: String,
    }
})

const emit = defineEmits([
    'update:isDrawerOpen',
    'durationData',
    'userId'
])

const snacMsg = ref('')
const isSnackbarVisible = ref(false)
const snackbarColor = ref('success')
const isFormValid = ref(false)
const refForm = ref()
const durationData = ref();
const isUpdate = ref(false)
// const employee = ref(props.durationData ? props.durationData.employee : '')
const hours = ref(props.durationData ? props.durationData.hours : 0)
const minutes = ref(props.durationData ? props.durationData.minutes : 0)
const defaultPrice = ref(props.durationData ? props.durationData.price : '')
const status = ref(props.durationData ? props.durationData.status : true)

// Function to handle service Duration input changes
const handleInput = (data) => {

    if (hours.value < 0 || hours.value > 24) {
        alert("Please enter a value between 0 and 24.");
        hours.value = Math.max(0, Math.min(hours.value, 24));
    } else if (minutes.value < 0 || minutes.value > 55) {
        alert("Please enter a value between 0 and 55.");
        minutes.value = Math.max(0, Math.min(minutes.value, 55));
    }
};

durationData.value = JSON.parse(localStorage.getItem('durationData'));


const checkEdit = () => {
    if (props.durationData != null) {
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
const rawToken = localStorage.getItem('accessToken');
if (!rawToken) {
    throw new Error('No access token found');
}

// Parse token (handle cases where it's stored as JSON string)
let accessToken;
try {
    accessToken = JSON.parse(rawToken);
} catch (e) {
    accessToken = rawToken; // If it's not JSON, use directly
}

const onSubmit = async () => {
    refForm.value?.validate().then(async ({ valid }) => {
        if (valid) {
            if (hours.value != 0 || minutes.value != 0 && defaultPrice.value != 0) {
                emit('durationData', {
                    // employee: employee.value,
                    hours: hours.value,
                    minutes: minutes.value,
                    price: defaultPrice.value,
                    status: status.value,
                })

                // employee.value = localUserData && localUserData.user_id ? localUserData.user_id : 'Not Found';
                if (!isUpdate.value) {
                    const formData = new FormData();
                    // formData.append("employee", employee.value)
                    formData.append("hours", hours.value)
                    formData.append("minutes", minutes.value)
                    formData.append("price", defaultPrice.value)
                    formData.append("status", status.value)

                    await axios.post(`/api/auth/Service/Walking/duration/add/`, formData, {
                        headers: {
                            Authorization: `Bearer ${accessToken}`,
                            'Content-Type': 'multipart/form-data'
                        },
                    }).then((response) => {
                        if (response.status === 201) {
                            handleResponseSuccess(response)
                            isUpdate.value = false
                            closeNavigationDrawer()
                        }
                    }).catch((e) => {
                        console.log(e);
                        handleResponseError(e)
                    })

                } else {
                    await onUpdateWalkingDuration()
                }
            } else {
                snacMsg.value = 'Please enter Hours or Minutes before submitting.'
                snackbarColor.value = 'error'
                isSnackbarVisible.value = true
            }

        }
    })
}

const onUpdateWalkingDuration = async () => {
    const formData = new FormData();
    // formData.append("employee", employee.value)
    formData.append("hours", hours.value)
    formData.append("minutes", minutes.value)
    formData.append("price", defaultPrice.value)
    formData.append("status", status.value)

    try {
        const response = await axios.post(`/api/auth/Service/Walking/duration/update/?id=${props.durationData.id}`, formData, {
            headers: {
                Authorization: `Bearer ${accessToken}`,
                'Content-Type': 'multipart/form-data'
            },
        })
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
        <VNavigationDrawer persistent :width="500" location="end" class="scrollable-content"
            :model-value="props.isDrawerOpen" @update:model-value="handleDrawerModelValueUpdate">
            <!-- 👉 Title -->
            <AppDrawerHeaderSection title="Create Walking Duration" @cancel="closeNavigationDrawer" />

            <PerfectScrollbar :options="{ wheelPropagation: false }">
                <VCard flat>
                    <VCardText>

                        <!-- 👉 Form -->
                        <VForm ref="refForm" v-model="isFormValid" @submit.prevent="onSubmit">
                            <VRow>
                                <VCol cols="6" style="position: relative !important;">
                                    <div class="hours-input">
                                        <label for="hours">Enter Hours:</label>
                                        <AppTextField type="number" id="hours" v-model="hours" min="0" max="24" step="1"
                                            @input="handleInput(hours)" placeholder="Enter hours" />
                                    </div>
                                </VCol>

                                <VCol cols="6">
                                    <div class="hours-input">
                                        <label for="hours">Enter Minutes:</label>
                                        <div prepend-icon="tabler-plus">
                                        </div>
                                        <AppTextField type="number" id="minutes" v-model="minutes" min="0" max="60"
                                            step="1" @input="handleInput(minutes)" placeholder="Enter hours" />
                                    </div>
                                </VCol>

                                <!-- 👉 Default Price -->
                                <VCol cols="12">
                                    <AppTextField v-model="defaultPrice" label="Default Price" placeholder="Price"
                                        :rules="[requiredValidator]" />
                                </VCol>

                                <VDivider class="mb-2" />

                                <!-- 👉 Status -->
                                <VCol cols="12">
                                    <VSwitch v-model="status" label="Status" />
                                </VCol>

                                <VSpacer />

                                <div class="layout-footer">
                                    <div class="footer-content-container">
                                        <!-- 👉 Submit and Cancel -->
                                        <VCol cols="12" class="styleBtns">
                                            <VBtn type="submit" class="me-3">
                                                {{ isUpdate ? 'Update' : 'Submit' }}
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

<style lang="css">
.styleBtns {
    margin-left: -26px !important;
}

.removePaddingchips {
    padding: 0;
}

.svg.iconify {
    block-size: 0.8em;
    inline-size: 0.8em;
    padding-left: 0px;
}

.timesPrice {
    display: flex;
    justify-content: space-around;
    margin-bottom: 20px !important;
}

/* .titleTimes {} */
</style>
