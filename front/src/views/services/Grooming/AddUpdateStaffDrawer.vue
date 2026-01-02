<script setup>
import { addUpdateStaffGrooming } from '@/apiServices/Grooming/api';
import axios from 'axios';
import { watch } from 'vue';
import { PerfectScrollbar } from 'vue3-perfect-scrollbar';


const props = defineProps({
    isDrawerOpen: {
        type: Boolean,
        required: true,
    },
    serviceData: {
        required: true,
        type: String,
        default: () => ({}),
    },
    userId: {
        required: true,
        type: String
    }

})

console.log('props.serviceData', props.serviceData);
console.log('props.userId',  props.userId);



const handleDrawerModelValueUpdate = val => {
    emit('update:isDrawerOpen', val)
}

const emit = defineEmits([
    'update:isDrawerOpen', 'serviceData',
])
const fetchingstaffsOriginal = ref([])
const allStaffData = ref([])
const selectedStaff = ref([])
const staff = ref([])
const refForm = ref()
const isSnackbarVisible = ref(false);
const snackbarColor = ref('success');
const snacMsg = ref('');

const route = useRoute()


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


const fetchGroomers = async () => {
    try {
        const response = await axios.post(`/api/auth/Service/Groomer/fetchAll/`, {
        },
    {
        headers: {
            Authorization: `Bearer ${accessToken}`,
            "Content-Type": "application/json"
        }
    }
    );

        if (response.status === 200) {
            fetchingstaffsOriginal.value = response.data.groomers;
            allStaffData.value = response.data.groomers;
            fetchExisStaffDataFromProps();
        }
    } catch (error) {
        console.error(error);
        handleResponseError(error)
    }
}
const fetchExisStaffDataFromProps = () => {
    if (props.serviceData.staff.length != 0) {
        props.serviceData.staff.forEach(element => {
            const data = fetchingstaffsOriginal.value.find(item => item.id == element);
            selectedStaff.value.push(data);
            allStaffData.value = allStaffData.value.filter(item => item.id !== element);

        });
    }
}

fetchGroomers()

const onSubmit = async () => {
    refForm.value?.validate().then(async ({ valid }) => {
        if (valid) {
            emit('serviceData', {
                serviceImage: props.serviceData.serviceImage,
                categoryChoiceId: props.serviceData.categoryChoiceId,
                serviceName: props.serviceData.serviceName,
                serviceDuration: props.serviceData.serviceDuration,
                defaultPrice: props.serviceData.defaultPrice,
                description: props.serviceData.description,
                avatar: props.serviceData.avatarImg,
                status: props.serviceData.status,
            })

            let staffIds = [];
            selectedStaff.value.forEach(data => {
                staffIds.push(data.id)
            });

            try {
                const response = await addUpdateStaffGrooming(props.serviceData.id, staffIds, props.userId);
                if (response.status === 200) {
                    handleResponseSuccess(response)
                    closeNavigationDrawer()
                }
            } catch (error) {
                console.error(error);
                handleResponseError(error)

            }


        }
    })
}

const removeFromSelectedList = (id) => {
    const data = fetchingstaffsOriginal.value.find(item => item.id === id);
    selectedStaff.value = selectedStaff.value.filter(item => item.id !== id);
    allStaffData.value.push(data);
}

watch(staff, (n) => {

    if (n[0]) {
        const data = fetchingstaffsOriginal.value.find(item => item.id === n[0]);
        selectedStaff.value.push(data)
        staff.value = [];
        // Remove the added items from fetchingstaffs
        allStaffData.value = allStaffData.value.filter(item => item.id !== n[0]);
    }
});

</script>

<template>
    <section>
        <VNavigationDrawer persistent :width="400" location="end" class="scrollable-content"
            :model-value="props.isDrawerOpen" @update:model-value="handleDrawerModelValueUpdate">
            <!-- 👉 Title -->
            <AppDrawerHeaderSection title="Create Service" @cancel="closeNavigationDrawer" />

            <PerfectScrollbar :options="{ wheelPropagation: false }">
                <VCard flat>
                    <VCardText>
                        <!-- 👉 Form -->
                        <VForm ref="refForm" v-model="isFormValid" @submit.prevent="onSubmit">
                            <VRow>
                                <!-- 👉 Staffs Name -->
                                <AppSelect v-model="staff" :items="allStaffData" item-title="fullName" item-value="id"
                                    :menu-props="{ maxHeight: '400' }" label="Select" placeholder="Select staff"
                                    persistent-hint :multiple="true" :rules="[requiredValidator]" />

                            </VRow>
                            <div class="mt-8">
                                <VRow v-for="staff in selectedStaff" class="mt-2 mb-3 dataRow">
                                    <VAvatar size="35" start color="primary">
                                        <VImg
                                            v-if="staff.avatar != '' && staff.avatar != null && staff.avatar != undefined"
                                            :src="staff.avatar" />
                                        <span v-else style="margin-top: 1px !important;" class="text-xs">{{
                                            String(staff.fullName).charAt(0).toUpperCase() }}</span>
                                    </VAvatar>
                                    <span class="text-capitalize font-weight-medium ml-3">{{ staff.fullName }}</span>
                                    <VSpacer />
                                    <VIcon icon="tabler-trash" color="error" @click="removeFromSelectedList(staff.id)">
                                    </VIcon>
                                </VRow>
                            </div>

                            <VRow>
                                <VBtn block type="submit" class="mt-6 mb-3">
                                    Update
                                </VBtn>

                                <VBtn block type="reset" variant="tonal" color="secondary"
                                    @click="closeNavigationDrawer">
                                    Cancel
                                </VBtn>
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
/* .styleBtns {
    margin-left: -26px
} */

.removePaddingchips {
    padding: 0;
}

.dataRow {
    display: flex;
    align-items: center !important;
}
</style>
