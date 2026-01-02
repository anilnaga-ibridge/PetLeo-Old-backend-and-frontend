<script setup>
import { requiredValidator } from '@/@core/utils/validators';
import appConfig from '@/services/appConfig';
import avatar1 from '@images/avatars/avatar-1.png';
import axios from 'axios';
import { PerfectScrollbar } from 'vue3-perfect-scrollbar';

const props = defineProps({
    isDrawerOpen: {
        type: Boolean,
        required: true,
    },
    groomingServiceData: {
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
    'groomingServiceData',
    'services',
    'categories',
])

const snacMsg = ref('')
const isSnackbarVisible = ref(false)
const snackbarColor = ref('success')
const isFormValid = ref(false)
const refForm = ref()
const groomingServiceData = ref();
const isUpdate = ref(false)
const category = ref(props.groomingServiceData ? props.groomingServiceData.groomingCategory : '')
const serviceName = ref(props.groomingServiceData ? props.groomingServiceData.serviceName : '')
const serviceDuration = ref(props.groomingServiceData ? props.groomingServiceData.serviceDuration : '')
const defaultPrice = ref(props.groomingServiceData ? props.groomingServiceData.defaultPrice : '')
const status = ref(props.groomingServiceData ? props.groomingServiceData.status : true)
const description = ref(props.groomingServiceData ? props.groomingServiceData.description : '')
// avatarImgavatarImg
const refInputEl = ref()
const avatar = ref(props.groomingServiceData ? props.groomingServiceData.avatar : [])
const avatarImg = ref(avatar1)
const choosenAvatar = ref(props.groomingServiceData ? props.groomingServiceData.avatar : '')

const categoryForChoices = ref([])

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


const fetchCategoriesForDropDown = async () => {
    try {
        const response = await axios.post(`/api/auth/Service/Grooming/Category/fetchAll/`, {},
            {
                headers: {
                    Authorization: `Bearer ${accessToken}`,
                    "Content-Type": "application/json"
                }
            }
        )
        if (response.status == 200) {
            categoryForChoices.value = response.data.categories;
        }
    } catch (error) {
        console.error(error);
    }
}

fetchCategoriesForDropDown()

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

const checkEdit = () => {
    if (props.groomingServiceData != null) {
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
    isSnackbarVisible.value = true;
    snackbarColor.value = 'success';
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
            emit('groomingServiceData', {
                serviceImage: avatar.value,
                groomingCategory: category.value,
                serviceName: serviceName.value,
                serviceDuration: serviceDuration.value,
                defaultPrice: defaultPrice.value,
                description: description.value,
                status: status.value,
            })


            if (!isUpdate.value) {
                const formData = new FormData();
                const avatarImage = choosenAvatar.value;
                formData.append("groomingCategory", category.value)
                formData.append("serviceName", serviceName.value)
                formData.append("serviceDuration", serviceDuration.value)
                formData.append("defaultPrice", defaultPrice.value)
                formData.append("description", description.value)
                formData.append("status", status.value)
                if (avatarImage) {
                    formData.append("serviceImage", avatarImage);
                }
                await axios.post(`/api/auth/Service/Grooming/service/add/`, formData, {
                    headers: {
                        Authorization: `Bearer ${accessToken}`,
                        'Content-Type': 'multipart/form-data'
                    },
                }).then((response) => {
                    if (response.status === 201) {
                        handleResponseSuccess(response)
                        closeNavigationDrawer()

                    }
                }).catch((e) => {
                    console.error(e);
                    handleResponseError(e)
                })

            } else {
                await onUpdateGroomingService()
            }
        }
    })
}

const onUpdateGroomingService = async () => {
    const formData = new FormData();
    const avatarImage = choosenAvatar.value;
    formData.append("groomingCategory", category.value)
    formData.append("serviceName", serviceName.value)
    formData.append("serviceDuration", serviceDuration.value)
    formData.append("defaultPrice", defaultPrice.value)
    formData.append("description", description.value)
    formData.append("status", status.value)
    if (avatarImage) {
        formData.append("avatar", avatarImage);
    }
    try {
        const response = await axios.post(`/api/auth/Service/Grooming/service/update/?id=${props.groomingServiceData.id}`, formData, {
            headers: {
                Authorization: `Bearer ${accessToken}`,
                'Content-Type': 'multipart/form-data'
            },
        })

        if (response.status === 200) {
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
                                    <AppSelect v-model="category" :items="categoryForChoices" item-title="categoryName"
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
