<script setup>
import { requiredValidator } from '@/@core/utils/validators';
import avatar1 from '@images/avatars/avatar-1.png';
import axios from 'axios';
import { PerfectScrollbar } from 'vue3-perfect-scrollbar';

const props = defineProps({
    isDrawerOpen: {
        type: Boolean,
        required: true,
    },
    trainingFacilityData: {
        required: true,
        type: String,
        default: () => ({}),
    },
    userId: {
        type: String,
        required: true
    }
})


const emit = defineEmits([
    'update:isDrawerOpen',
    'trainingFacilityData',
])


const snacMsg = ref('')
const isSnackbarVisible = ref(false)
const snackbarColor = ref('success')
const isFormValid = ref(false)
const refForm = ref()
const trainingFacilityData = ref();
const isUpdate = ref(false)
const serviceName = ref(props.trainingFacilityData ? props.trainingFacilityData.serviceName : '')
const employee = ref(props.trainingFacilityData ? props.trainingFacilityData.employee : '')
// const serviceDuration = ref(props.trainingFacilityData ? props.trainingFacilityData.serviceDuration : {
//     hours: 0,
//     minutes: 0,
// })
const serviceDuration = ref(props.trainingFacilityData ? props.trainingFacilityData.serviceDuration : [])
const hours = ref(0)
const minutes = ref(0)
const defaultPrice = ref(0)
const status = ref(props.trainingFacilityData ? props.trainingFacilityData.status : true)
const description = ref(props.trainingFacilityData ? props.trainingFacilityData.description : '')
const refInputEl = ref()
const avatar = ref(props.trainingFacilityData ? props.trainingFacilityData.avatar : [])
const avatarImg = ref(avatar1)
const choosenAvatar = ref(props.trainingFacilityData ? props.trainingFacilityData.avatar : '')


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

const changeAvatar = file => {
    const fileReader = new FileReader()
    const { files } = file.target
    if (files && files.length) {
        choosenAvatar.value = files[0];

        fileReader.readAsDataURL(files[0])
        fileReader.onload = () => {
            if (typeof fileReader.result === 'string')
                avatarImg.value = fileReader.result
        }
    }
}

// reset avatar image
const resetAvatar = () => {
    avatarImg.value = '';
}

trainingFacilityData.value = JSON.parse(localStorage.getItem('trainingFacilityData'));


const checkEdit = () => {
    if (props.trainingFacilityData != null) {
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

const localUserData = JSON.parse(localStorage.getItem('trainingFacilityData'));// Get token from storage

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

            if (hours.value != 0 || minutes.value != 0 && defaultPrice.value != 0) {
                serviceDuration.value.push({
                    id: await generateRandomTwoDigitNumber(),
                    hours: hours.value,
                    minutes: minutes.value,
                    price: defaultPrice.value
                })
            }

            emit('trainingFacilityData', {
                avatar: avatar.value,
                // employee: employee.value,
                serviceName: serviceName.value,
                serviceDuration: JSON.stringify(serviceDuration.value),
                defaultPrice: defaultPrice.value,
                description: description.value,
                status: status.value,
                // avatar: avatarImg.value,
            })
            employee.value = localUserData && localUserData.user_id ? localUserData.user_id : 'Not Found';
            if (!isUpdate.value) {
                const formData = new FormData();
                const avatarImage = choosenAvatar.value;
                // formData.append("employee", employee.value)
                formData.append("serviceName", serviceName.value)
                formData.append("serviceDuration", JSON.stringify(serviceDuration.value))
                formData.append("defaultPrice", defaultPrice.value)
                formData.append("description", description.value)
                formData.append("status", status.value)
                if (avatarImage) {
                    formData.append("avatar", avatarImage);
                }
                await axios.post(`/api/auth/Service/Training/serviceFacility/add/`, formData, {
                    headers: {
                        Authorization: `Bearer ${accessToken}`,
                        'Content-Type': 'multipart/form-data'
                    },
                }).then((response) => {
                    if (response.status === 201) {
                        snacMsg.value = 'Boarder added updated successfully.'
                        snackbarColor.value = 'success'
                        isUpdate.value = false
                        closeNavigationDrawer()
                        handleResponseSuccess(response)

                    }
                }).catch((e) => {
                    console.error(e);
                    handleResponseError(e)
                })

            } else {
                await onUpdateTrainingService()
            }
        }
    })
}

const onUpdateTrainingService = async () => {
    const formData = new FormData();
    const avatarImage = choosenAvatar.value;
    // formData.append("employee", employee.value)
    formData.append("serviceName", serviceName.value)
    formData.append("serviceDuration", JSON.stringify(serviceDuration.value))
    formData.append("defaultPrice", defaultPrice.value)
    formData.append("description", description.value)
    formData.append("status", status.value)
    if (avatarImage) {
        formData.append("avatar", avatarImage);
    }
    try {
        const response = await axios.post(`/api/auth/Service/Training/serviceFacility/update/?id=${props.trainingFacilityData.id}`, formData, {
            headers: {
                Authorization: `Bearer ${accessToken}`,
                'Content-Type': 'multipart/form-data'
            },
        })
        if (response.status === 200) {
            snacMsg.value = 'Boarder details updated successfully.'
            isSnackbarVisible.value = true
            snackbarColor.value = 'success'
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

const addMoreServiceDurationAPI = async () => {
    if (hours.value != 0 || minutes.value != 0 && defaultPrice.value != 0) {
        serviceDuration.value.push({
            id: await generateRandomTwoDigitNumber(),
            hours: hours.value,
            minutes: minutes.value,
            price: defaultPrice.value
        })

        hours.value = 0
        minutes.value = 0
        defaultPrice.value = 0;
    } else {
        snacMsg.value = 'Before add new timings fill the required details.'
        snackbarColor.value = 'error'
        isSnackbarVisible.value = true
    }


}


const generateRandomTwoDigitNumber = () => {
    return Math.floor(Math.random() * 90) + 10;
};

// Function to remove an item by ID
const removeTimePriceFromList = (id) => {
    serviceDuration.value = serviceDuration.value.filter(item => item.id !== id);
};
</script>

<template>
    <section>
        <VNavigationDrawer persistent :width="800" location="end" class="scrollable-content"
            :model-value="props.isDrawerOpen" @update:model-value="handleDrawerModelValueUpdate">
            <!-- 👉 Title -->
            <AppDrawerHeaderSection title="Create Service" @cancel="closeNavigationDrawer" />

            <PerfectScrollbar :options="{ wheelPropagation: false }">
                <VCard flat>
                    <VCardText>
                        <VCardText class="d-flex">
                            <VAvatar rounded size="100" class="me-6" :image="avatarImg" />

                            <form class="d-flex flex-column justify-center gap-4">
                                <div class="d-flex flex-wrap gap-2">
                                    <VBtn color="primary" @click="refInputEl?.click()">
                                        <VIcon icon="tabler-cloud-upload" class="d-sm-none" />
                                        <span class="d-none d-sm-block">Upload new photo</span>
                                    </VBtn>

                                    <input ref="refInputEl" type="file" name="file" accept=".jpeg,.png,.jpg,GIF" hidden
                                        @input="changeAvatar">

                                    <VBtn type="reset" color="secondary" variant="tonal" @click="resetAvatar">
                                        <span class="d-none d-sm-block">Reset</span>
                                        <VIcon icon="tabler-refresh" class="d-sm-none" />
                                    </VBtn>
                                </div>

                                <p class="text-body-1 mb-0">
                                    Allowed JPG, GIF or PNG. Max size of 800K
                                </p>
                            </form>
                        </VCardText>

                        <!-- 👉 Form -->
                        <VForm ref="refForm" v-model="isFormValid" @submit.prevent="onSubmit">
                            <VRow>
                                <!-- 👉 Service Name -->
                                <VCol cols="12">
                                    <AppTextField v-model="serviceName" label="Service Name" placeholder="Service Name"
                                        :rules="[requiredValidator]" />
                                </VCol>

                                <!-- 👉 Description -->
                                <VCol cols="12">
                                    <AppTextField v-model="description" label="Description" placeholder="Description" />
                                </VCol>



                                <VRow cols="12">
                                    <VCol cols="4" class="mb-2" style="position: relative !important;">
                                        <div class="hours-input">
                                            <!-- <label for="hours">Enter Hours:</label> -->
                                            <AppTextField type="number" id="hours" label="Enter Hours:" v-model="hours" min="0" max="24"
                                                step="1" @input="handleInput(hours)" placeholder="Enter hours" />
                                        </div>
                                    </VCol>

                                    <VCol cols="4" class="mb-2" style="position: relative !important;">
                                        <div class="hours-input">
                                            <!-- <VRow class="addNewBtn"><label for="hours">Enter Minutes: </label>
                                            </VRow> -->
                                            <AppTextField type="number" id="hours" label="Enter Minutes:" v-model="minutes" min="0" max="24"
                                                step="1" @input="handleInput(hours)" placeholder="Enter hours" />
                                        </div>
                                    </VCol>

                                    <!-- 👉 Default Price -->
                                    <VCol cols="3" class="mb-2" style="position: relative !important;">
                                        <div class="hours-input">
                                            <AppTextField v-model="defaultPrice" label="Default Price"
                                                placeholder="Price" :rules="[requiredValidator]" />
                                        </div>
                                        <!-- <span @click="addMoreServiceDurationAPI"
                                        style="color: blue !important; cursor: pointer !important;" typeof="link">
                                        <VIcon class="styleIcon" icon="tabler-plus"></VIcon>Add
                                        New
                                    </span> -->

                                    </VCol>

                                    <VCol cols="1" class="mt-6" style="position: relative !important; margin-left: -15px !important;">
                                         <IconBtn @click="addMoreServiceDurationAPI">
                                                <VIcon color="primary" icon="tabler-square-rounded-check-filled" />
                                            </IconBtn>
                                    </VCol>


                                </VRow>


                                <VDivider class="mb-2" />

                                <VCol cols="12">
                                    <div v-for="item in serviceDuration" :key="index"
                                        v-if="serviceDuration.length != 0">
                                        <VRow class="timesPrice" :rules="[requiredValidator]">
                                            <span class="text-capitalize font-weight-medium">
                                                {{ item.hours }} hours
                                            </span>
                                            <span class="text-capitalizont-weight-medium">
                                                {{ item.minutes }} minutes
                                            </span>
                                            <span class="text-capitalize font-weight-medium">
                                                {{ item.price }} price
                                            </span>
                                            <VIcon @click="removeTimePriceFromList(item.id)" icon="tabler-trash"
                                                color="error" />
                                        </VRow>
                                    </div>
                                </VCol>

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

<style lang="scss">
.addNewBtn {
    margin: 0px !important;
    display: flex !important;
    justify-content: space-between !important;

}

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
