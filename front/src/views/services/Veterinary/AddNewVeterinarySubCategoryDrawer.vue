<script setup>

import { fetchAllCategoriesByServicesGlobal } from '@/apiServices/MainCategories/api';
import avatar1 from '@images/avatars/avatar-1.png';
import axios from 'axios';
import { PerfectScrollbar } from 'vue3-perfect-scrollbar';


const props = defineProps({
    isDrawerOpen: {
        type: Boolean,
        required: true,
    },
    vetSubCategoryData: {
        required: true,
        type: String,
        default: () => ({}),
    },
    userId: {
        required: true,
        type: String
    }

})

const emit = defineEmits([
    'update:isDrawerOpen',
    'vetSubCategoryData',
])

const snacMsg = ref('')
const isSnackbarVisible = ref(false)
const snackbarColor = ref('success')
const isFormValid = ref(false)
const refForm = ref()
const vetSubCategoryData = ref();
const isUpdate = ref(false)
const category = ref(props.vetSubCategoryData ? props.vetSubCategoryData.category : '')
const categoryName = ref(props.vetSubCategoryData ? props.vetSubCategoryData.category : '')
const subCategory = ref(props.vetSubCategoryData ? props.vetSubCategoryData.subcategoryName : '')
const status = ref(props.vetSubCategoryData ? props.vetSubCategoryData.status : false)
// avatarImgavatarImg
const refInputEl = ref()
const avatar = ref(props.vetSubCategoryData ? props.vetSubCategoryData.avatar : [])
const avatarImg = ref(avatar1)
const choosenAvatar = ref(props.vetSubCategoryData ? props.vetSubCategoryData.avatar : '')
const categoryForChoices = ref([])


const fetchCategoriesByService = async () => {
    try {
        const response = await fetchAllCategoriesByServicesGlobal('veterinary', props.userId);
        if (response.status == 200) {
            categoryForChoices.value = response.data.sub_categories
        }
    } catch (error) {
        console.error(error);
    }
}

fetchCategoriesByService()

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

vetSubCategoryData.value = JSON.parse(localStorage.getItem('vetSubCategoryData'));


const checkEdit = () => {
    if (props.vetSubCategoryData != null) {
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
            emit('vetSubCategoryData', {
                avatar: avatar.value,
                category: categoryName.value,
                subCategory: subCategory.value,
                status: status.value,
            })

            if (!isUpdate.value) {
                const formData = new FormData();
                const avatarImage = choosenAvatar.value;

                formData.append("category", categoryName.value)
                formData.append("subcategoryName", subCategory.value)
                formData.append("status", status.value)
                if (avatarImage) {
                    formData.append("subCategory_image", avatarImage);
                }

                await axios.post(`/api/auth/Service/Veterinary/category/add/`, formData, {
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
                await onUpdateSubCategory()
            }
        }
    })
}

const onUpdateSubCategory = async () => {
    const formData = new FormData();
    const avatarImage = choosenAvatar.value;
    formData.append("categoryId", categoryName.value)
    formData.append("subcategoryId", props.vetSubCategoryData.id)
    formData.append("subcategoryName", subCategory.value)
    formData.append("status", status.value)
    if (avatarImage) {
        formData.append("avatar", avatarImage);
    }
    try {
        const response = await axios.post(`/api/auth/Service/Veterinary/category/update/?id=${props.vetSubCategoryData.id}`, formData, {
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
        console.log(error);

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
            <AppDrawerHeaderSection :title="props.vetSubCategoryData ? 'Edit Sub Category' : 'Create Sub Category'"
                @cancel="closeNavigationDrawer" />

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
                                <!-- 👉 Name -->
                                <VCol cols="12">
                                    <AppSelect v-model="categoryName" :items="categoryForChoices"
                                        item-title="categoryName" item-value="id" label="Select Category"
                                        :rules="[requiredValidator]" />
                                </VCol>

                                <!-- 👉 Sub category Name -->
                                <VCol cols="12">
                                    <AppTextField v-model="subCategory" label="Sub-Category Name"
                                        placeholder="Sub-Category Name" :rules="[requiredValidator]" />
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
