<script setup>
import { requiredValidator } from '@/@core/utils/validators';
import avatar1 from '@images/avatars/avatar-1.png';
import axios from 'axios';
import { watch } from 'vue';
import { PerfectScrollbar } from 'vue3-perfect-scrollbar';
const route = useRoute()


const props = defineProps({
    isDrawerOpen: {
        type: Boolean,
        required: true,
    },
    vetServiceFacilityData: {
        required: true,
        type: String,
        default: () => ({}),
    },
    services: {
        type: Array,
        default: () => [],
    },
    categories: {
        type: Array,
        default: () => [],
    },
    userId: {
        required: true,
        type: String,
    }
})

const emit = defineEmits([
    'update:isDrawerOpen',
    'vetServiceFacilityData',
    'services',
    'categories',
    'userId',
])

const snacMsg = ref('')
const isSnackbarVisible = ref(false)
const snackbarColor = ref('success')
const isFormValid = ref(false)
const refForm = ref()
const vetServiceFacilityData = ref();
const isUpdate = ref(false)
const category = ref(props.vetServiceFacilityData ? props.vetServiceFacilityData.category : '')
// const subcategory = ref()
const serviceName = ref(props.vetServiceFacilityData ? props.vetServiceFacilityData.serviceName : '')
const serviceDuration = ref(props.vetServiceFacilityData ? props.vetServiceFacilityData.serviceDuration : '')
const defaultPrice = ref(props.vetServiceFacilityData ? props.vetServiceFacilityData.defaultPrice : '')
const status = ref(props.vetServiceFacilityData ? props.vetServiceFacilityData.status : true)
const description = ref(props.vetServiceFacilityData ? props.vetServiceFacilityData.description : '')
const refInputEl = ref()
const avatar = ref(props.vetServiceFacilityData ? props.vetServiceFacilityData.avatar : [])
const avatarImg = ref(avatar1)
const choosenAvatar = ref(props.vetServiceFacilityData ? props.vetServiceFacilityData.avatar : '')
// const staff = ref(props.vetServiceFacilityData ? props.vetServiceFacilityData.staff : [])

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

// vetServiceFacilityData.value = JSON.parse(localStorage.getItem('vetServiceFacilityData'));


const checkEdit = () => {
    if (props.vetServiceFacilityData != null) {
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
            emit('vetServiceFacilityData', {
                serviceImage: avatar.value,
                category: category.value,
                // subcategory: subcategory.value,
                serviceName: serviceName.value,
                serviceDuration: serviceDuration.value,
                defaultPrice: defaultPrice.value,
                description: description.value,
                status: status.value,
            })

            if (!isUpdate.value) {
                const formData = new FormData();

                const avatarImage = choosenAvatar.value;
                formData.append("category", category.value)
                // formData.append("subcategory", subcategory.value)
                formData.append("serviceName", serviceName.value)
                formData.append("serviceDuration", serviceDuration.value)
                formData.append("defaultPrice", defaultPrice.value)
                formData.append("description", description.value)
                formData.append("status", status.value)

                // formData.append("staff", props.vetServiceFacilityData.staff)


                if (avatarImage) {
                    formData.append("serviceImage", avatarImage);
                }
                await axios.post(`/api/auth/Service/Veterinary/service/add/`, formData, {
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
                    console.error(e);
                    handleResponseError(e)
                })

            } else {
                await onUpdateServiceFacility()
            }
        }
    })
}

const onUpdateServiceFacility = async () => {
    const formData = new FormData();
    const avatarImage = choosenAvatar.value;
    formData.append("categoryId", category.value)
    // formData.append("subcategoryId", subcategory.value)
    formData.append("serviceName", serviceName.value)
    formData.append("serviceDuration", serviceDuration.value)
    formData.append("defaultPrice", defaultPrice.value)
    formData.append("description", description.value)
    formData.append("status", status.value)


    if (avatarImage) {
        formData.append("avatar", avatarImage);
    }

    try {
        const response = await axios.post(`/api/auth/Service/Veterinary/service/update/?id=${props.vetServiceFacilityData.id}`, formData, {
            headers: {
                Authorization: `Bearer ${accessToken}`,
                'Content-Type': 'multipart/form-data'
            },
        })

        if (response.status === 200) {
            snacMsg.value = 'Boarder details updated successfully.'
            handleResponseSuccess(response)
            closeNavigationDrawer()
        }
    } catch (error) {
        handleResponseError(error)
    }
}

const handleDrawerModelValueUpdate = val => {
    emit('update:isDrawerOpen', val)
}

const servicesChoiceData = ref([])
const fetchAllCategories = async () => {
    try {
        const response = await axios.post(`/api/auth/Service/Veterinary/Category/fetchAll/`, {},
            {
                headers: {
                    Authorization: `Bearer ${accessToken}`,
                    "Content-Type": "application/json"
                }
            }
        );
        if (response.status == 200) {

            servicesChoiceData.value = response.data.categories

        }
    } catch (error) {
        console.error(error);
    }
}
watch(fetchAllCategories)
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

                                <!-- 👉 Service Duration -->
                                <VCol cols="12">
                                    <AppTextField v-model="serviceDuration" label="Service Duration (Minutes)"
                                        placeholder="Service Duration" :rules="[requiredValidator]" />
                                </VCol>

                                <!-- 👉 Default Price -->
                                <VCol cols="12">
                                    <AppTextField v-model="defaultPrice" label="Default Price"
                                        placeholder="Default Price" :rules="[requiredValidator]" />
                                </VCol>


                                <!-- 👉 Select Category -->
                                <VCol cols="12">
                                    <AppSelect v-model="category" :items="servicesChoiceData" item-title="categoryName"
                                        item-value="id" label="Select Category" :rules="[requiredValidator]" />
                                </VCol>

                                <!-- 👉 Description -->
                                <VCol cols="12">
                                    <AppTextField v-model="description" label="Description" placeholder="Description" />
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

<style lang="css">
.styleBtns {
    margin-left: -26px !important;
}

.removePaddingchips {
    padding: 0;
}
</style>
