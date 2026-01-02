<script setup>
import AppTextarea from '@/@core/components/app-form-elements/AppTextarea.vue'
import avatar1 from '@images/avatars/avatar-14.png'

import {
    emailValidator,
    mobileNumberValidator,
    requiredValidator
} from '@validators'
import axios from 'axios'
import { useTheme } from 'vuetify'

const userData = ref()
const vuetifyTheme = useTheme()
const currentTheme = vuetifyTheme.current.value.colors
const currentTab = ref(0)
const snacMsg = ref('')
const isSnackbarVisible = ref(false)
const snackbarColor = ref('success')
const resendVisible = ref(true)

//contact info
const contactRef = ref()
const contactName = ref('')
const contact = ref()
const contactEmail = ref()
const avatarImg = ref(avatar1)
const choosenAvatar = ref('')
const refInputEl = ref()
const otp = ref()
const isOtpVisible = ref(false)
//business overview
const businessType = ref()
const businessCategory = ref()
const businessDescription = ref()
const businessOverviewRef = ref()
const businessTypeOptions = ref(["type1", "type2", "type3", "type4", "type5"])
const businessCategoryOptions = ref(["category1", "category2", "category3", "category4", "category5"])
//business details
const businessDetailsRef = ref()
const businessPan = ref()
const businessName = ref()
const authorizedSignatoryPan = ref()
const panOwnerName = ref()
const billingLabel = ref()
const address = ref()
const pincode = ref()
const landmark = ref()
const city = ref()
const state = ref()
const operationalAddress = ref(true)
const otherAddress = ref('')
const gstIn = ref()
const capitalizedLabel = label => {
    const convertLabelText = label.toString()

    return convertLabelText.charAt(0).toUpperCase() + convertLabelText.slice(1)
}
const capitalizeauthorizedSignatoryPan = (data) => {
    authorizedSignatoryPan.value = data.toUpperCase();
}

const capitalizeBusinessPan = (data) => {
    businessPan.value = data.toUpperCase();
}

const stateList = [
    "Andhra Pradesh",
    "Arunachal Pradesh",
    "Assam",
    "Bihar",
    "Chattisgarh",
    "Goa",
    "Gujarat",
    "Haryana",
    "Himachal Pradesh",
    "Jharkhand",
    "Karnataka",
    "Kerala",
    "Madhya Pradesh",
    "Maharashtra",
    "Manipur",
    "Meghalaya",
    "Mizoram",
    "Nagaland",
    "Odisha",
    "Punjab",
    "Rajasthan",
    "Sikkim",
    "Tamil Nadu",
    "Telangana",
    "Tripura",
    "Uttar Pradesh",
    "Uttarakhand",
    "West Bengal",
]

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

//Document verification
const documentVerificationRef = ref()
const aadharNumber = ref('')
const businessRegistrationProofFile = ref([])
const companyPanFile = ref([])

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


const fetchUserDataFromLocal = async () => {
    userData.value = JSON.parse(localStorage.getItem('userData'))

    contact.value = userData.value.contact ? userData.value.contact : '';
    contactName.value = userData.value.contactName ? userData.value.contactName : null;
    contactEmail.value = userData.value.email ? userData.value.email : '';
    avatarImg.value = userData.value && userData.value.avatar ? userData.value.avatar : avatarImg.value;

    businessType.value = userData.value.business_type ? userData.value.business_type : '';
    businessCategory.value = userData.value.business_category ? userData.value.business_category : '';
    businessDescription.value = userData.value.business_description ? userData.value.business_description : '';

    businessPan.value = userData.value.business_pan ? userData.value.business_pan : '';
    businessName.value = userData.value.business_name ? userData.value.business_name : '';
    authorizedSignatoryPan.value = userData.value.authorised_signatory_pan ? userData.value.authorised_signatory_pan : '';
    panOwnerName.value = userData.value.pan_owner_name ? userData.value.pan_owner_name : '';
    billingLabel.value = userData.value.billing_label ? userData.value.billing_label : '';
    address.value = userData.value.address ? userData.value.address : '';
    pincode.value = userData.value.pincode ? userData.value.pincode : '';
    landmark.value = userData.value.landmark ? userData.value.landmark : '';
    city.value = userData.value.city ? userData.value.city : '';
    state.value = userData.value.state ? userData.value.state : '';
    operationalAddress.value = userData.value.operational_address ? userData.value.operational_address : operationalAddress.value;
    otherAddress.value = userData.value.other_address ? userData.value.other_address : '';
    gstIn.value = userData.value.gstIn ? userData.value.gstIn : '';

    aadharNumber.value = userData.value.aadharCardNumber ? userData.value.aadharCardNumber : '';
    businessRegistrationProofFile.value = userData.value.documents && userData.value.documents.business_registration_proof ? userData.value.documents.business_registration_proof : [];
    companyPanFile.value = userData.value.documents && userData.value.documents.company_pan_file ? userData.value.documents.company_pan_file : [];
}


const isUserFirstTime = ref(false)

const checkUserIsFirstTime = () => {
    if (userData.value) {
        const isFirstTime = userData.value.is_allFields_verified
        isUserFirstTime.value = true
    }
}

fetchUserDataFromLocal()
checkUserIsFirstTime()

const onContactSubmit = () => {
    contactRef.value?.validate().then(async ({ valid: isValid }) => {
        if (isValid) {
            const formData = new FormData();

            formData.append("email", contactEmail.value);
            formData.append("avatar", choosenAvatar.value);
            // formData.append("contact", contact.value);
            formData.append("contactName", contactName.value);
            try {
                const contactVerifyResponse = await axios.post('/api/auth/ServiceProvider/verifyEmail/', formData, {
                    headers: {
                        Authorization: `Bearer ${accessToken}`,
                        'Content-Type': 'multipart/form-data'
                    }
                });
                if (contactVerifyResponse.status == 200) {
                    // localStorage.setItem('userData', JSON.stringify(userData))
                    isOtpVisible.value = true;
                    visibleResend();
                }
            } catch (error) {
                console.error(error);
            }
        }
    })
};

const onSubmitForContact = () => {

    if (isOtpVisible.value) {
        verifyOTP();
    } else {
        onContactSubmit()
    }
}

const verifyOTP = async () => {
    try {
        const otpResponse = await axios.post('/api/auth/ServiceProvider/verifyOTP/', {
            contact: contact.value,
            otp: otp.value
        }, 
    {
        headers: {
            Authorization: `Bearer ${accessToken}`,
            "Content-Type": "application/json"
        }
    }
    );
        if (otpResponse.status == 200) {
            isOtpVisible.value = false
            resendVisible.value = true
            localStorage.setItem('userData', JSON.stringify(otpResponse.data.userData))
            fetchUserDataFromLocal();
            currentTab.value = 1
            //localStorage.setItem('userAbilities', JSON.stringify(userAbilities))
        } else {
            if (otpResponse.status == 400) {

            }
        }
    } catch (error) {
        console.error(e)
        if (e.response.status == 400) {
            snacMsg.value = `Invalid OTP! Please Enter a valid OTP.`
            snackbarColor.value = 'error'
            isSnackbarVisible.value = true
        } else {
            snacMsg.value = `Error sending the OTP! please try again`
            snackbarColor.value = 'error'
            isSnackbarVisible.value = true
        }
    }
}

const visibleResend = () => {
    setTimeout(() => {
        // snacMsg.value = 'Did not receive OTP? Click On `Resend` to receive a New OTP.'
        // snackbarColor.value = 'error'
        // isSnackbarVisible.value = true
        resendVisible.value = false

    }, 3000)
}

watch(otp, newValue => {
    if (newValue.length === 4) {
        // verifyOTP()
    }
})

const resendOtp = () => {
    if (!resendVisible.value) {
        axios.post('/api/auth/ServiceProvider/resendOTP/', {
            email: contactEmail.value,
            otp: otp.value,
        },
    {
        headers: {
            Authorization: `Bearer ${accessToken}`,
            "Content-Type": "application/json"
        }
    }
    ).then(r => {
            if (r.status == 200) {

                snacMsg.value = `OTP resent successfully`
                snackbarColor.value = 'success'
                isSnackbarVisible.value = true
            }

            return null
        }).catch(e => {
            console.error(e)
            snacMsg.value = 'Error resending the otp! please try again'
            snackbarColor.value = 'error'
            isSnackbarVisible.value = true
        })
    }
}

const onSubmitBusinessOverview = async () => {
    const user_id = userData.value.id

    businessOverviewRef.value?.validate().then(async ({ valid: isValid }) => {
        // contactRef.value?.validate().then(async ({ valid: isValid })
        if (isValid) {
            try {
                const businessOverviewResponse = await axios.post(`/api/auth/ServiceProvider/updateBusinessOverview/?id=${user_id}`, {
                    business_type: businessType.value,
                    business_category: businessCategory.value,
                    business_description: businessDescription.value,
                },
            {
                headers: {
                    Authorization: `Bearer ${accessToken}`,
                    "Content-Type": "application/json"
                }
            }
            )
                if (businessOverviewResponse.status == 200) {
                    localStorage.setItem('userData', JSON.stringify(businessOverviewResponse.data.userData))
                    fetchUserDataFromLocal();
                    currentTab.value = 2
                }
            } catch (error) {
                console.log(error);
                if (e.response.status == 400) {
                    snacMsg.value = `Unable to update the details! Please try again later.`
                    snackbarColor.value = 'error'
                    isSnackbarVisible.value = true
                } else {
                    snacMsg.value = `Error saving the details! Please try again later.`
                    snackbarColor.value = 'error'
                    isSnackbarVisible.value = true
                }
            }
        }
    })
}

const onSubmitBusinessDetails = async () => {
    const user_id = userData.value.id

    businessDetailsRef.value?.validate().then(async ({ valid: isValid }) => {
        if (isValid) {
            try {
                const businessDetailsResponse = await axios.post(`/api/auth/ServiceProvider/updateBusinessDetails/`, {
                    business_pan: businessPan.value,
                    business_name: businessName.value,
                    authorised_signatory_pan: authorizedSignatoryPan.value,
                    pan_owner_name: panOwnerName.value,
                    billing_label: billingLabel.value,
                    address: address.value,
                    pincode: pincode.value,
                    landmark: landmark.value,
                    city: city.value,
                    state: state.value,
                    operational_address: operationalAddress.value,
                    other_address: otherAddress.value,
                    gstIn: gstIn.value,
                },
            {
                headers: {
                    Authorization: `Bearer ${accessToken}`,
                    "Content-Type": "application/json"
                }
            }
            )

                if (businessDetailsResponse.status == 200) {
                    localStorage.setItem('userData', JSON.stringify(businessDetailsResponse.data.userData))
                    fetchUserDataFromLocal();

                    currentTab.value = 3;
                }
            } catch (error) {
                console.log(error);
                if (e.response.status == 400) {
                    snacMsg.value = `Unable to update the details! Please try again later.`
                    snackbarColor.value = 'error'
                    isSnackbarVisible.value = true
                } else {
                    snacMsg.value = `Error saving the details! Please try again later.`
                    snackbarColor.value = 'error'
                    isSnackbarVisible.value = true
                }
            }
        }
    })
}

const onSubmitDocumentVerification = async () => {
    const user_id = userData.value.id;

    documentVerificationRef.value?.validate().then(async ({ valid: isValid }) => {
        if (isValid) {
            const formData = new FormData();

            const businessRegistrationDocs = businessRegistrationProofFile.value[0]; // Assuming this is a file object
            const companyPancard = companyPanFile.value[0];
            const aadharNumberValue = aadharNumber.value; // Assuming this is a string or file

            formData.append("business_registration_proof", businessRegistrationDocs);
            formData.append("company_pan_file", companyPancard);
            formData.append("aadharCardNumber", aadharNumberValue);

            try {
                const documentVerificationResponse = await axios.post(`/api/auth/ServiceProvider/updateDocumentVerification/?id=${user_id}`, formData, {
                    headers: {
                        Authorization: `Bearer ${accessToken}`,
                        'Content-Type': 'multipart/form-data'
                    }
                });

                if (documentVerificationResponse.status === 200) {
                    localStorage.setItem('userData', JSON.stringify(documentVerificationResponse.data.userData));
                    isUserFirstTime.value = false
                }
            } catch (error) {
                console.log(error);
                if (e.response.status == 400) {
                    snacMsg.value = `Unable to update the details! Please try again later.`
                    snackbarColor.value = 'error'
                    isSnackbarVisible.value = true
                } else {
                    snacMsg.value = `Error saving the details! Please try again later.`
                    snackbarColor.value = 'error'
                    isSnackbarVisible.value = true
                }
            }
        }
    });
};
</script>

<template>
    <section>
        <VDialog v-model="isUserFirstTime" max-width="750">

            <VCard class="fixed-card">
                <div class="d-flex card-content">
                    <div class="tabs-container">
                        <!-- square-check-filled square-rounded-x -->
                        <VTabs v-model="currentTab" direction="vertical" class="mt-4" style="position: fixed;">
                            <VTab>
                                <VIcon start
                                    :icon="userData.is_email_verified ? 'tabler-square-check-filled' : 'tabler-square-rounded-x'"
                                    :class="userData.is_email_verified ? 'icongreen' : 'iconred'" />
                                Contact Info
                            </VTab>

                            <VTab>
                                <VIcon start
                                    :icon="userData.is_businessOverview_verified ? 'tabler-square-check-filled' : 'tabler-square-rounded-x'"
                                    :class="userData.is_businessOverview_verified ? 'icongreen' : 'iconred'" />
                                Business Overview
                            </VTab>

                            <VTab>
                                <VIcon start
                                    :icon="userData.is_businessDetails_verified ? 'tabler-square-check-filled' : 'tabler-square-rounded-x'"
                                    :class="userData.is_businessDetails_verified ? 'icongreen' : 'iconred'" />
                                Business Details
                            </VTab>

                            <VTab>
                                <VIcon start
                                    :icon="userData.is_allFields_verified ? 'tabler-square-check-filled' : 'tabler-square-rounded-x'"
                                    :class="userData.is_allFields_verified ? 'icongreen' : 'iconred'" />
                                Document Verification
                            </VTab>
                        </VTabs>
                    </div>

                    <VCardText class="mt-4">
                        <VWindow v-model="currentTab" class="ms-3">
                            <!-- Contact Info -->
                            <VWindowItem>
                                <div class="text-center mb-4">Contact Information</div>

                                <VCardText class="d-flex">
                                    <!-- 👉 Avatar -->
                                    <VAvatar rounded size="100" class="me-6" :image="avatarImg" />

                                    <!-- 👉 Upload Photo -->
                                    <form class="d-flex flex-column justify-center gap-4">
                                        <div class="d-flex flex-wrap gap-2">
                                            <VBtn color="primary" @click="refInputEl?.click()">
                                                <VIcon icon="tabler-cloud-upload" class="d-sm-none" />
                                                <span class="d-none d-sm-block">Upload new photo</span>
                                            </VBtn>

                                            <input ref="refInputEl" type="file" name="file" accept=".jpeg,.png,.jpg,GIF"
                                                hidden @input="changeAvatar">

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

                                <VForm ref="contactRef" @submit.prevent="onSubmitForContact"
                                    :disabled="userData.is_email_verified ? userData.is_email_verified : false">
                                    <!-- Contact Name -->
                                    <div>
                                        <VCol cols="12">
                                            <AppTextField v-model="contactName"
                                                :disabled="userData.contactName ? userData.contactName : false"
                                                label="Contact Name" autofocus
                                                :rules="[requiredValidator, alphaDashValidator]" />
                                        </VCol>
                                    </div>
                                    <!-- Contact -->
                                    <div>
                                        <VCol cols="12">
                                            <AppTextField v-model="contact" :disabled="contact" label="Contact number"
                                                autofocus :rules="[requiredValidator, mobileNumberValidator]" />
                                        </VCol>
                                    </div>
                                    <!-- Contact Email -->
                                    <div>
                                        <VCol cols="12">
                                            <AppTextField v-model="contactEmail" label="Contact Email" autofocus
                                                :rules="[requiredValidator, emailValidator]" />
                                        </VCol>
                                    </div>
                                    <div v-if="isOtpVisible">
                                        <VCol cols="12">
                                            <AppTextField v-model="otp" label="Enter OTP" autofocus
                                                :rules="[requiredValidator]" :maxlength='4' />
                                        </VCol>
                                    </div>
                                    <div class="d-flex align-center justify-center">
                                        <span :aria-disabled="resendVisible" class="me-1">Didn't get the mail?</span>
                                        <a href="#" :class="{ 'disabled-link': resendVisible }"
                                            @click.prevent="resendOtp">Resend</a>
                                    </div>
                                    <VCol cols="12 justify-end">
                                        <VRow class="mt-3 justify-end">
                                            <VBtn
                                                :disabled="userData.is_email_verified ? userData.is_email_verified : false"
                                                class="mt-3" type="submit">Verify</VBtn>
                                        </VRow>
                                    </VCol>

                                </VForm>
                            </VWindowItem>

                            <!-- Business Overview -->
                            <VWindowItem>
                                <div class="text-center mb-4">Business Overview</div>

                                <VForm ref="businessOverviewRef" @submit.prevent="onSubmitBusinessOverview"
                                    :disabled="userData.is_businessOverview_verified ? userData.is_businessOverview_verified : false">
                                    <!-- Business Type -->
                                    <div>
                                        <VCol cols="12">
                                            <VSelect v-model="businessType" :items="businessTypeOptions"
                                                label="Business Type" placeholder="Business Type" autofocus
                                                :rules="[requiredValidator, alphaDashValidator]" />
                                        </VCol>

                                    </div>
                                    <!-- Business Category -->
                                    <div>
                                        <VCol cols="12">
                                            <VSelect v-model="businessCategory" :items="businessCategoryOptions"
                                                label="Business Category" placeholder="Business Type" autofocus
                                                :rules="[requiredValidator]" />
                                        </VCol>
                                    </div>
                                    <!-- Business Description -->
                                    <div>
                                        <VCol cols="12">
                                            <AppTextField v-model="businessDescription" label="Business Description"
                                                autofocus :rules="[requiredValidator]" />
                                        </VCol>
                                    </div>
                                    <!-- <VRow class="mt-3 justify-end">
                                        <VCol cols="auto">
                                            <VBtn class="mt-3" type="submit">Verify</VBtn>
                                        </VCol>
                                    </VRow> -->
                                    <VCol cols="12 justify-end">
                                        <VRow class="mt-3 justify-end">
                                            <VBtn
                                                :disabled="userData.is_businessOverview_verified ? userData.is_businessOverview_verified : false"
                                                class="mt-3" type="submit">Verify</VBtn>
                                        </VRow>
                                    </VCol>

                                </VForm>
                            </VWindowItem>

                            <!-- Business Details -->
                            <VWindowItem>
                                <div class="text-center mb-4">Business Details</div>

                                <VForm ref="businessDetailsRef" @submit.prevent="onSubmitBusinessDetails"
                                    :disabled="userData.is_businessDetails_verified ? userData.is_businessDetails_verified : false">
                                    <!-- Business PAN -->
                                    <div>
                                        <VCol cols="12">
                                            <AppTextField v-model="businessPan" label="Business PAN" autofocus
                                                :rules="[requiredValidator, alphaDashValidator]" :maxlength="10"
                                                @input="capitalizeBusinessPan(businessPan)" />
                                        </VCol>
                                    </div>
                                    <!-- Business Name -->
                                    <div>
                                        <VCol cols="12">
                                            <AppTextField v-model="businessName" label="Business Name" autofocus
                                                :rules="[requiredValidator]" />
                                        </VCol>
                                    </div>
                                    <!-- Authorized Signatory PAN -->
                                    <div>
                                        <VCol cols="12">
                                            <AppTextField v-model="authorizedSignatoryPan"
                                                label="Authorized Signatory PAN" autofocus :rules="[requiredValidator]"
                                                :maxlength="10"
                                                @input="capitalizeauthorizedSignatoryPan(authorizedSignatoryPan)" />
                                        </VCol>
                                    </div>
                                    <!-- Pan Owner's Name -->
                                    <div>
                                        <VCol cols="12">
                                            <AppTextField v-model="panOwnerName" label="PAN Owner's Name" autofocus
                                                :rules="[requiredValidator]" />
                                        </VCol>

                                    </div>
                                    <!-- Billing label -->
                                    <div>
                                        <VCol cols="12">
                                            <AppTextField v-model="billingLabel" label="Billing Label" autofocus
                                                :rules="[requiredValidator]" />
                                        </VCol>
                                    </div>
                                    <!-- Address -->
                                    <div>
                                        <VCol cols="12">
                                            <AppTextField v-model="address" label="Address" autofocus
                                                :rules="[requiredValidator]" />
                                        </VCol>
                                    </div>
                                    <!-- Pincode -->
                                    <div>
                                        <VCol cols="12">
                                            <AppTextField v-model="pincode" label="Pincode" autofocus
                                                :rules="[requiredValidator]" :maxlength="6" />
                                        </VCol>
                                    </div>
                                    <!-- Pincode -->
                                    <div>
                                        <VCol cols="12">
                                            <AppTextField v-model="landmark" label="Landmark" autofocus
                                                :rules="[requiredValidator]" />
                                        </VCol>
                                    </div>
                                    <!-- City -->
                                    <div>
                                        <VCol cols="12">
                                            <AppTextField v-model="city" label="City" autofocus
                                                :rules="[requiredValidator]" />
                                        </VCol>
                                    </div>
                                    <!-- State -->
                                    <div>
                                        <VCol cols="12">
                                            <AppAutocomplete v-model="state" :items="stateList" label="State"
                                                :rules="[requiredValidator]" />
                                        </VCol>
                                    </div>
                                    <!-- Operational Address -->
                                    <div>
                                        <VCol cols="12">
                                            <VCheckbox v-model="operationalAddress"
                                                label="Operational Address(Use sameaddress)" />
                                        </VCol>
                                    </div>
                                    <div v-if="!operationalAddress">
                                        <VCol cols="12">
                                            <AppTextarea v-model="otherAddress" label="Address" />
                                        </VCol>
                                    </div>
                                    <!-- GSTIN -->
                                    <div>
                                        <VCol cols="12">
                                            <VRow no-gutters>
                                                <VCol cols="12" md="3" class="d-flex align-items-center">
                                                    <label class="v-label text-body-2 text-high-emphasis"
                                                        for="genderHorizontalIcons">GSTIN</label>
                                                </VCol>

                                                <VCol cols="12" md="9">
                                                    <VRow>
                                                        <VCol cols="12">
                                                            <VCheckbox v-model="gstIn"
                                                                value="We have a registered GSTIN"
                                                                label="We have a registered GSTIN"
                                                                prepend-inner-icon="tabler-male" />

                                                            <VCheckbox v-model="gstIn"
                                                                value="We don't have a registered GSTIN"
                                                                label="We don't have a registered GSTIN"
                                                                prepend-inner-icon="tabler-female" />

                                                        </VCol>

                                                    </VRow>
                                                </VCol>
                                            </VRow>
                                        </VCol>
                                    </div>
                                    <!-- <VRow class="mt-3 justify-end">
                                        <VCol cols="auto">
                                            <VBtn class="mt-3" type="submit">Verify</VBtn>
                                        </VCol>
                                    </VRow> -->
                                    <VCol cols="12 justify-end">
                                        <VRow class="mt-3 justify-end">
                                            <VBtn
                                                :disabled="userData.is_businessDetails_verified ? userData.is_businessDetails_verified : false"
                                                class="mt-3" type="submit">Verify</VBtn>
                                        </VRow>
                                    </VCol>

                                </VForm>
                            </VWindowItem>

                            <!-- Document Verification -->
                            <VWindowItem>
                                <div class="text-center mb-4">Document Verification</div>

                                <VForm ref="documentVerificationRef" @submit.prevent="onSubmitDocumentVerification"
                                    :disabled="userData.is_allFields_verified ? userData.is_allFields_verified : false">
                                    <!-- Aadhaar Verification -->
                                    <div>
                                        <VCol cols="12">
                                            <AppTextField v-model="aadharNumber" label="Aadhaar Verification"
                                                placeholder="Aadhaar Number" autofocus :rules="[requiredValidator,]"
                                                :maxlength="16" />
                                        </VCol>
                                    </div>
                                    <!-- Business Registration Proof &  Company PAN-->
                                    <div>
                                        <VCol cols="12">
                                            <Vrow>
                                                <VFileInput v-model="businessRegistrationProofFile" :loading="loading"
                                                    color="primary" label="Business Registration Proof" class="mb-3" />

                                                <VFileInput v-model="companyPanFile" class="mt-3 mb-3"
                                                    :loading="loading" color="primary" label="Company PAN" />
                                            </Vrow>
                                        </VCol>
                                    </div>
                                    <!-- <VRow class="mt-3 justify-end">
                                        <VCol cols="auto">
                                            <VBtn class="mt-3" type="submit">Verify</VBtn>
                                        </VCol>
                                    </VRow> -->
                                    <VCol cols="12 justify-end">
                                        <VRow class="mt-3 justify-end">
                                            <VBtn
                                                :disabled="userData.is_allFields_verified ? userData.is_allFields_verified : false"
                                                class="mt-3" type="submit">Verify</VBtn>
                                        </VRow>
                                    </VCol>

                                </VForm>
                            </VWindowItem>
                        </VWindow>
                    </VCardText>
                </div>
            </VCard>
            <VSnackbar v-model="isSnackbarVisible" timeout="3000" :color="snackbarColor">
                <div class="text-center">
                    {{ snacMsg }}
                </div>
            </VSnackbar>
        </VDialog>

    </section>
</template>

<style lang="scss">
@use "@core/scss/template/libs/apex-chart.scss";

.disabled-link {
    pointer-events: none;
    opacity: 0.5;
    cursor: not-allowed;
}

.dialogCard {
    height: 500px !important;
}

.fixed-card {
    height: 100vh;
    /* Adjust this height as needed */
}

.card-content {
    display: flex;
    height: 100%;
}

.tabs-container {
    min-width: 200px;
    /* Adjust the width as needed */
}

.scrollable-content {
    overflow-y: auto;
    flex-grow: 1;
}

.icongreen {
    color: rgb(10, 241, 10)
}

.iconred {
    color: red
}
</style>


<!--
  <script setup>
  const currentTab = ref(0)
  </script>

  
-->