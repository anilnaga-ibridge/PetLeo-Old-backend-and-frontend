<script setup>
import { FetchAllCommissions } from '@/apiServices/Settings/api';
import avatar1 from '@images/avatars/avatar-1.png';
import {
    emailValidator,
    mobileNumberValidator,
    requiredValidator
} from '@validators';
import axios from 'axios';
import { PerfectScrollbar } from 'vue3-perfect-scrollbar';
import AddNewCommission from '@/views/settings/AddNewCommissionDialogue.vue'
import AddEditStaffRoleDialog from '@/pages/serviceProvider/staff/NewAddEditStaffDialog.vue';
import appConfig from '@/services/appConfig';


const props = defineProps({
    isDrawerOpen: {
        type: Boolean,
        required: true,
    },
    vetenarianData: {
        required: true,
        type: String,
        default: () => ({}),
    },
    serviceFacilities_data: {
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
    'vetenarianData',
    'serviceFacilities',
    'categories',
])

const commissionItems = ref()
const petCareCenterItems = ref(['item1', 'item2', 'item3'])
const snacMsg = ref('')
const isSnackbarVisible = ref(false)
const snackbarColor = ref('success')
const isFormValid = ref(false)
const refForm = ref()
const vetenarianData = ref();
const isUpdate = ref(false)
const fullName = ref(props.vetenarianData ? props.vetenarianData.fullName : '')
const email = ref(props.vetenarianData ? props.vetenarianData.email : '')
const contact = ref(props.vetenarianData ? props.vetenarianData.contact : '')
const gender = ref(props.vetenarianData ? props.vetenarianData.gender : '')
const commission = ref(props.vetenarianData ? props.vetenarianData.commission : null)
const petCareCenter = ref(props.vetenarianData ? props.vetenarianData.petCareCenter : '')
const selectServices = ref(props.vetenarianData && props.vetenarianData.serviceFacility ? props.vetenarianData.serviceFacility : []);
const aboutSelf = ref(props.vetenarianData ? props.vetenarianData.aboutSelf : '')
const expert = ref(props.vetenarianData ? props.vetenarianData.expert : '')
const facebookLink = ref(props.vetenarianData ? props.vetenarianData.facebookLink : '')
const instagramLink = ref(props.vetenarianData ? props.vetenarianData.instagramLink : '')
const twitterLink = ref(props.vetenarianData ? props.vetenarianData.twitterLink : '')
const dribbleLink = ref(props.vetenarianData ? props.vetenarianData.dribbleLink : '')
const address = ref(props.vetenarianData ? props.vetenarianData.address : '')
const latitudes = ref(props.vetenarianData ? props.vetenarianData.latitudes : '')
const longitudes = ref(props.vetenarianData ? props.vetenarianData.longitudes : '')
const verificationStatus = ref(props.vetenarianData ? props.vetenarianData.verificationStatus : false)
const blocked = ref(props.vetenarianData ? props.vetenarianData.blocked : false)
const status = ref(props.vetenarianData ? props.vetenarianData.status : false)
// avatarImgavatarImg
const refInputEl = ref()
const avatar = ref(props.vetenarianData ? props.vetenarianData.avatar : [])
const avatarImg = ref(props.vetenarianData ? props.vetenarianData.avatar : avatar1)
const choosenAvatar = ref(props.vetenarianData ? props.vetenarianData.avatar : '')
const roles_permissions = ref(props.vetenarianData ? props.vetenarianData.roles_permissions : null)
const is_verified = ref(true)

watch(roles_permissions)


const staffRoleItems = ref([])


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

const fetchAllStaffRoles = async () => {
    if (appConfig.user_role === 'company') {
        try {
            const response = await axios.post(`/api/auth/SuperAdmin/staff/rolesAndPermissions/fetchByUserId/?user_id=${props.userId}`, {},
                {
                    headers: {
                        "Authorization": `Bearer ${accessToken}`,
                        "Content-Type": "multipart/form-data",
                    },
                }
            )
            if (response.status === 200) {
                staffRoleItems.value = response.data.roles
            }
        } catch (error) {
            console.log(error);

        }
    } else {
        staffRoleItems.value = [{
            role: 'Individual',
            role_value: 'individual'
        }]
    }

}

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

vetenarianData.value = JSON.parse(localStorage.getItem('vetenarianData'));


const checkEdit = () => {
    if (props.vetenarianData != null) {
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

const fetchAllCommission = async () => {
    try {
        const res = await FetchAllCommissions(props.userId);
        if (res.status === 200) {
            commissionItems.value = res.data.results;
        }
    } catch (error) {
        console.error(error);

    }
}

const onSubmit = async () => {
    refForm.value?.validate().then(async ({ valid }) => {
        if (valid) {
            emit('vetenarianData', {
                fullName: fullName.value,
                email: email.value,
                contact: contact.value,
                gender: gender.value,
                commission: commission.value,
                serviceFacility: selectServices.value,
                petCareCenter: petCareCenter.value,
                aboutSelf: aboutSelf.value,
                expert: expert.value,
                facebookLink: facebookLink.value,
                instagramLink: instagramLink.value,
                twitterLink: twitterLink.value,
                dribbleLink: dribbleLink.value,
                address: address.value,
                latitudes: latitudes.value,
                longitudes: longitudes.value,
                verificationStatus: verificationStatus.value,
                blocked: blocked.value,
                status: status.value,
                avatar: avatar.value,
                roles_permissions: roles_permissions.value,
                is_verified: is_verified.value,
            })
            // const validServiceFacilityIds = selectServices.value.filter(id => id !== null && id !== undefined);
            if (!isUpdate.value) {
                const formData = new FormData();
                const avatarImage = choosenAvatar.value;
                // Append all form data fields to FormData
                formData.append("fullName", fullName.value);
                formData.append("email", email.value);
                formData.append("contact", contact.value);
                formData.append("gender", gender.value);
                formData.append("commission", JSON.stringify(commission.value));
                // formData.append("serviceFacility", JSON.stringify(selectServices.value));
                selectServices.value.forEach(id => {
                    formData.append("serviceFacility", id);
                });
                formData.append("petCareCenter", petCareCenter.value);
                formData.append("aboutSelf", aboutSelf.value);
                formData.append("expert", expert.value);
                formData.append("facebookLink", facebookLink.value);
                formData.append("instagramLink", instagramLink.value);
                formData.append("twitterLink", twitterLink.value);
                formData.append("dribbleLink", dribbleLink.value);
                formData.append("address", address.value);
                formData.append("latitudes", latitudes.value);
                formData.append("longitudes", longitudes.value);
                formData.append("verificationStatus", verificationStatus.value);
                formData.append("blocked", blocked.value);
                formData.append("status", status.value);
                formData.append("roles_permissions", roles_permissions.value);
                formData.append("is_verified", is_verified.value);
                if (avatarImage) {
                    formData.append("avatar", avatarImage);
                }

                await axios.post(`/api/auth/Service/Veterinarian/add/`, formData, {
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
                await onUpdateVeterinarian()
            }
        }
    })
}

const onUpdateVeterinarian = async () => {
    const formData = new FormData();
    const avatarImage = choosenAvatar.value;

    if (avatarImage) {
        formData.append("avatar", avatarImage);
    }
    formData.append("fullName", fullName.value);
    formData.append("email", email.value);
    formData.append("contact", contact.value);
    formData.append("gender", gender.value);
    formData.append("commission", JSON.stringify(commission.value));
    // formData.append("serviceFacility", JSON.stringify(selectServices.value));
    selectServices.value.forEach(id => {
        formData.append("serviceFacility", id);
    });
    formData.append("petCareCenter", petCareCenter.value);
    formData.append("aboutSelf", aboutSelf.value);
    formData.append("expert", expert.value);
    formData.append("facebookLink", facebookLink.value);
    formData.append("instagramLink", instagramLink.value);
    formData.append("twitterLink", twitterLink.value);
    formData.append("dribbleLink", dribbleLink.value);
    formData.append("address", address.value);
    formData.append("latitudes", latitudes.value);
    formData.append("longitudes", longitudes.value);
    formData.append("verificationStatus", verificationStatus.value);
    formData.append("blocked", blocked.value);
    formData.append("status", status.value);
    formData.append("roles_permissions", roles_permissions.value)
    formData.append("is_verified", is_verified.value)
    try {
        const response = await axios.post(`/api/auth/Service/Veterinarian/update/?id=${props.vetenarianData.id}`, formData, {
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

const isAddCommissionDialogueVisible = ref(false)
const isAddStaffRoleDialogVisible = ref(false)

const addCommissionDialogue = () => {
    isAddCommissionDialogueVisible.value = true
}
const addNewStaffRole = () => {
    isAddStaffRoleDialogVisible.value = true;
}

const handleDialogClose = () => {
    isAddCommissionDialogueVisible.value = false
    isAddStaffRoleDialogVisible.value = false
}

const handleDrawerModelValueUpdate = val => {
    emit('update:isDrawerOpen', val)
}
fetchAllCommission()
fetchAllStaffRoles()

watch(isAddCommissionDialogueVisible, (newVal, oldVal) => {
    if(newVal != oldVal) {
        fetchAllCommission()
    }   
})

watch(isAddStaffRoleDialogVisible, (newVal, oldVal) => {
    if(newVal != oldVal) {
        fetchAllStaffRoles()
    }   
})
</script>

<template>
    <section>
        <VNavigationDrawer persistent :width="950" location="end" class="scrollable-content"
            :model-value="props.isDrawerOpen" @update:model-value="handleDrawerModelValueUpdate">
            <!-- 👉 Title -->
            <AppDrawerHeaderSection title="Create Veterinarian" @cancel="closeNavigationDrawer" />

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
                                <VCol cols="6">
                                    <AppTextField v-model="fullName" :rules="[requiredValidator]" label="Full Name"
                                        placeholder="Full Name" />
                                </VCol>

                                <!-- 👉 Contact -->
                                <VCol cols="6">
                                    <AppTextField v-model="contact" label="Mobile" placeholder="Number" prefix="+91"
                                        :rules="[requiredValidator, mobileNumberValidator]" :maxlength="10" />
                                </VCol>

                                <!-- 👉 Email -->
                                <VCol cols="12">
                                    <AppTextField v-model="email" label="Email" placeholder="Email"
                                        :rules="[requiredValidator, emailValidator]" />
                                </VCol>

                                <VCol cols="12">
                                    <VRow no-gutters :rules="[requiredValidator]">
                                        <VCol cols="12" md="3" class="d-flex align-items-center">
                                            <label class="v-label" for="genderHorizontalIcons">Gender (Optional)</label>
                                        </VCol>

                                        <VCol cols="12" md="9">
                                            <VRow>
                                                <VCol cols="4">
                                                    <VCheckbox v-model="gender" value="male" label="Male"
                                                        prepend-inner-icon="tabler-male" />
                                                </VCol>
                                                <VCol cols="4">
                                                    <VCheckbox v-model="gender" value="female" label="Female"
                                                        prepend-inner-icon="tabler-female" />
                                                </VCol>
                                                <VCol cols="4">
                                                    <VCheckbox v-model="gender" value="other" label="Other"
                                                        prepend-inner-icon="tabler-transgender" />
                                                </VCol>
                                            </VRow>
                                        </VCol>
                                    </VRow>
                                </VCol>

                                <VCol cols="12">
                                    <div>
                                        <VBtn @click="addNewStaffRole" class="commission-btn">Add Staff Role</VBtn>
                                    </div>
                                    <AppSelect v-model="roles_permissions" :items="staffRoleItems"
                                        item-title="staff_role_name" item-value="id" chips label="Employee Role" />
                                </VCol>

                                <!-- 👉 Commission margin-left: 736px; -->
                                <VCol cols="12">
                                    <div>
                                        <VBtn @click="addCommissionDialogue" class="commission-btn">Add Commission
                                        </VBtn>
                                    </div>
                                    <AppSelect v-model="commission" :items="commissionItems" chips
                                        label="Select Commission" item-title="title" item-value="id"
                                        :rules="[requiredValidator]" />
                                </VCol>

                                <VCol cols="12">
                                    <AppSelect v-model="selectServices" :items="serviceFacilities_data"
                                        item-title="serviceName" item-value="id" label="Select Service"
                                        :rules="[requiredValidator]" multiple chips />
                                </VCol>

                                <!-- 👉 Pet care center -->
                                <VCol cols="6">
                                    <AppCombobox v-model="petCareCenter" :items="petCareCenterItems"
                                        label="Pet Care Center" placeholder="Select pet care select"
                                        :rules="[requiredValidator]" />
                                </VCol>

                                <!-- 👉 About Self -->
                                <VCol cols="6">
                                    <AppTextField v-model="aboutSelf" label="About Self" placeholder="About Self" />
                                </VCol>

                                <!-- 👉 Expert -->
                                <VCol cols="6">
                                    <AppTextField v-model="expert" label="Expert" placeholder="Expert" />
                                </VCol>

                                <!-- 👉 Facebook Link -->
                                <VCol cols="6">
                                    <AppTextField v-model="facebookLink" label="Facebook Link"
                                        placeholder="Facebook Link" />
                                </VCol>
                                <!-- 👉 Instagram Link -->
                                <VCol cols="6">
                                    <AppTextField v-model="instagramLink" label="Instagram Link"
                                        placeholder="Instagram Link" />
                                </VCol>
                                <!-- 👉 Twitter Link -->
                                <VCol cols="6">
                                    <AppTextField v-model="twitterLink" label="Twitter Link"
                                        placeholder="Twitter Link" />
                                </VCol>
                                <!-- 👉 Dribble Link -->
                                <VCol cols="6">
                                    <AppTextField v-model="dribbleLink" label="Dribble Link"
                                        placeholder="Dribble Link" />
                                </VCol>
                                <!-- 👉 Address -->
                                <VCol cols="12">
                                    <AppTextarea v-model="address" label="Address" placeholder="Address"
                                        :rules="[requiredValidator]" />
                                </VCol>

                                <!-- 👉 Latitudes -->
                                <VCol cols="6">
                                    <AppTextField v-model="latitudes" label="Latitudes" placeholder="Latitudes" />
                                </VCol>

                                <!-- 👉 Longitudes -->
                                <VCol cols="6">
                                    <AppTextField v-model="longitudes" label="Longitudes" placeholder="Longitudes" />
                                </VCol>

                                <!-- 👉 Status -->
                                <VCol cols="6">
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
                    <AddNewCommission v-if="isAddCommissionDialogueVisible"
                        v-model:isDrawerOpen="isAddCommissionDialogueVisible" :user-data="null" :is-update="false"
                        :userId="props.userId" @close-dialog="handleDialogClose" />

                    <AddEditStaffRoleDialog v-if="isAddStaffRoleDialogVisible"
                        v-model:isDialogVisible="isAddStaffRoleDialogVisible" :user-data="null" :is-update="false"
                        :userId="props.userId" @close-dialog="handleDialogClose" />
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
