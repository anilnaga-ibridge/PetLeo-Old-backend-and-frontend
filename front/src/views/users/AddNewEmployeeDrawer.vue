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
import appConfig from '@/services/appConfig';

const props = defineProps({
    isDrawerOpen: {
        type: Boolean,
        required: true,
    },
    userData: {
        required: true,
        type: String,
        default: () => ({}),
    },
    serviceFacilities: {
        type: Array,
        default: () => [],
    },
    userId: {
        type: String,
        required: true
    }
})

console.log('props.userData:', props.userData);


const emit = defineEmits([
    'update:isDrawerOpen',
    'userData',
    'serviceFacilities',
    'userId',
])

const commissionItems = ref([])
const petCareCenterItems = ref(['item1', 'item2', 'item3'])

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
fetchAllCommission()

const snacMsg = ref('')
const isSnackbarVisible = ref(false)
const snackbarColor = ref('success')
const isFormValid = ref(false)
const refForm = ref()
const userData = ref();
const isUpdate = ref(false)
const fullName = ref(props.userData ? props.userData.fullName : '')
const email = ref(props.userData ? props.userData.email : '')
const contact = ref(props.userData ? props.userData.contact : '')
const gender = ref(props.userData ? props.userData.gender : '')
const password = ref(props.userData ? props.userData.password : '')
const confirmPassword = ref(props.userData ? props.userData.password : '')
const commission = ref(props.userData ? props.userData.commission : [])
const petCareCenter = ref(props.userData ? props.userData.petCareCenter : '')
const aboutSelf = ref(props.userData ? props.userData.aboutSelf : '')
const expert = ref(props.userData ? props.userData.expert : '')
const facebookLink = ref(props.userData ? props.userData.facebookLink : '')
const instagramLink = ref(props.userData ? props.userData.instagramLink : '')
const twitterLink = ref(props.userData ? props.userData.twitterLink : '')
const dribbleLink = ref(props.userData ? props.userData.dribbleLink : '')
const address = ref(props.userData ? props.userData.address : '')
const latitudes = ref(props.userData ? props.userData.latitudes : '')
const longitudes = ref(props.userData ? props.userData.longitudes : '')
const verificationStatus = ref(props.userData ? props.userData.verificationStatus : false)
const blocked = ref(props.userData ? props.userData.blocked : false)
const status = ref(props.userData ? props.userData.status : false)
const user_type = ref(props.userData ? props.userData.role : '')
const userTypeItems = [
    { text: 'Boarder', value: 'boarder' },
    { text: 'Veterinarian', value: 'veterinarian' },
    { text: 'Trainer', value: 'trainer' },
    { text: 'Groomer', value: 'groomer' },
    { text: 'Day Caretaker', value: 'dayCaretaker' },
    { text: 'Pet Sitter', value: 'petSitter' },
    { text: 'Walker', value: 'walker' },
];
// avatarImgavatarImg
const refInputEl = ref()
const avatar = ref(props.userData ? props.userData.avatar : [])
const avatarImg = ref(avatar1)
const choosenAvatar = ref(props.userData ? props.userData.avatar : '')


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
            emit('userData', {
                fullName: fullName.value,
                email: email.value,
                contact: contact.value,
                gender: gender.value,
                // password: password.value,
                commission: commission.value,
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
                role: user_type.value
            })

            if (!isUpdate.value) {
                const formData = new FormData();
                // Append all form data fields to FormData
                formData.append("fullName", fullName.value);
                formData.append("email", email.value);
                formData.append("contact", contact.value);
                formData.append("gender", gender.value);
                formData.append("commission", JSON.stringify(commission.value));
                formData.append("petCareCenter", JSON.stringify(petCareCenter.value));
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
                formData.append("role", user_type.value);

                await axios.post(`/api/auth/SuperAdmin/Employee/add/?userId=${props.userId}`, formData, {
                    headers: {
                        Authorization: `Bearer ${accessToken}`,
                        'Content-Type': 'multipart/form-data'
                    },
                }).then((response) => {
                    if (response.status === 201) {
                        handleResponseSuccess(response);
                        closeNavigationDrawer()

                    }
                }).catch((e) => {
                    console.error(e);
                    handleResponseError(e)
                })

            } else {
                await onUpdateWalkingDuration()
            }
        }
    })
}
const onUpdateWalkingDuration = async () => {
    const formData = new FormData();
    formData.append("fullName", fullName.value);
    formData.append("email", email.value);
    formData.append("contact", contact.value);
    formData.append("gender", gender.value);
    formData.append("commission", JSON.stringify(commission.value));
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
    formData.append("role", user_type.value);

    try {
        const response = await axios.post(`/api/auth/SuperAdmin/Employee/update/?pk=${props.userData.id}&userId=${props.userId}`, formData, {
            headers: {
                Authorization: `Bearer ${accessToken}`,
                'Content-Type': 'multipart/form-data',
            },
        });

        if (response.status === 200) {
            isUpdate.value = false;
            handleResponseSuccess(response);
            closeNavigationDrawer();
        }
    } catch (error) {
        handleResponseError(error);
    }
};

const handleDrawerModelValueUpdate = val => {
    emit('update:isDrawerOpen', val)
}

</script>

<template>
    <section>
        <VNavigationDrawer persistent :width="950" location="end" class="scrollable-content"
            :model-value="props.isDrawerOpen" @update:model-value="handleDrawerModelValueUpdate">
            <!-- 👉 Title -->
            <AppDrawerHeaderSection title="Create Employee" @cancel="closeNavigationDrawer" />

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
                                    <AppTextField v-model="contact" label="Mobile" placeholder="Number"
                                        prefix="+91" :rules="[requiredValidator, mobileNumberValidator]" :maxlength="10" />
                                </VCol>

                                <!-- 👉 Email -->
                                <VCol cols="12">
                                    <AppTextField v-model="email" label="Email" placeholder="Email"
                                        :rules="[requiredValidator, emailValidator]" />
                                </VCol>

                                <VCol cols="12">
                                    <VRow no-gutters>
                                        <VCol cols="12" md="3" class="d-flex align-items-center">
                                            <label class="v-label" for="genderHorizontalIcons">Gender (Optional)</label>
                                        </VCol>

                                        <VCol cols="12" md="9">
                                            <VRow :rules="[requiredValidator]">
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

                                <!-- 👉 Commission -->
                                <VCol cols="12">
                                    <AppSelect v-model="commission" :items="commissionItems" item-title="title"
                                        item-value="id" chips label="Select Commission" :rules="[requiredValidator]" />
                                </VCol>

                                <VCol cols="12">
                                    <AppSelect v-model="user_type" :items="userTypeItems" item-title="text"
                                        item-value="value" label="Select User type" />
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
                </VCard>
            </PerfectScrollbar>
        </VNavigationDrawer>
        <VSnackbar v-model="isSnackbarVisible" timeout="3000" :color="snackbarColor" location="bottom start"
            transition="scroll-y-reverse-transition">
            <div>
                {{ snacMsg }}
            </div>
            <template #actions>
                <VBtn style="background-color: aliceblue;" color="primary" @click="isSnackbarVisible = false">
                    Close
                </VBtn>
            </template>
        </VSnackbar>
    </section>
</template>

<style lang="css">
.styleBtns {
    margin-left: -26px
}

.removePaddingchips {
    padding: 0;
}
</style>
