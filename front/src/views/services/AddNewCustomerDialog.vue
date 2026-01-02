<script setup>
import appConfig from '@/services/appConfig';
import AppSearchHeaderBg from '@images/pages/app-search-header-bg.png'
import {
    emailValidator,
    mobileNumberValidator,
    requiredValidator
} from '@validators';
import axios from 'axios';


const props = defineProps({
    isAddUserDrawerOpen: {
        type: Boolean,
        required: true,
    },
    userData: {
        required: true,
        type: String,
    }
})

const emit = defineEmits([
    'update:isAddUserDrawerOpen',
    'userData',
])

const snacMsg = ref('')
const isSnackbarVisible = ref(false)
const snackbarColor = ref('success')
const isFormValid = ref(false)
const refAddCustomerForm = ref()
const userData = ref();
const isUpdate = ref(false)
const fullName = ref(props.userData ? props.userData.fullName : '')
const email = ref(props.userData ? props.userData.email : '')
const contact = ref(props.userData ? props.userData.contact : '')
const gender = ref(props.userData ? props.userData.gender : '')
const password = ref(props.userData ? props.userData.password : '')
const confirmPassword = ref(props.userData ? props.userData.password : '')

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

// 👉 drawer close
const closeNavigationDrawer = () => {
    emit('update:isAddUserDrawerOpen', false)
    nextTick(() => {
        refAddCustomerForm.value?.reset()
        refAddCustomerForm.value?.resetValidation()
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
    refAddCustomerForm.value?.validate().then(async ({ valid }) => {
        if (valid) {
            emit('userData', {
                fullName: fullName.value,
                email: email.value,
                contact: contact.value,
                gender: gender.value,
                password: password.value,
                password: confirmPassword.value,
            })

            if (!isUpdate.value) {

                await axios.post(`/api/auth/Customer/add/`, {
                    fullName: fullName.value,
                    email: email.value,
                    contact: contact.value,
                    gender: gender.value,
                    password: password.value,
                    password: confirmPassword.value,
                },
                    {
                        headers: {
                            'Authorization': `Bearer ${accessToken}`,
                            'Content-Type': 'application/json'
                        }
                    }
                ).then((response) => {
                    if (response.status === 201) {
                        snacMsg.value = 'Customer added successfully.'
                        snackbarColor.value = 'success'
                        isUpdate.value = false
                        closeNavigationDrawer()
                    }
                }).catch((e) => {
                    console.error(e);
                    handleResponseError(e)
                })

            } else {
                await onUpdateCustomer()
            }
        }
    })
}

const onUpdateCustomer = async () => {
    try {
        const response = await axios.post(`/api/auth/Customer/update/?id=${props.userData.id}`, {
            fullName: fullName.value,
            email: email.value,
            contact: contact.value,
            gender: gender.value,
        },
            {
                headers: {
                    'Authorization': `Bearer ${accessToken}`,
                    'Content-Type': 'application/json'
                }
            }
        )
        if (response.status === 200) {
            snacMsg.value = 'Customer details updated successfully.'
            snackbarColor.value = 'success'
            isUpdate.value = false
            closeNavigationDrawer()
        }
    } catch (error) {
        handleResponseError(error)
    }
}

</script>

<template>
    <section>
        <VDialog v-model="props.isAddUserDrawerOpen" max-width="600" persistent>
            <!-- 👉 Title -->
            <DialogCloseBtn @click="closeNavigationDrawer" />


            <VCard title="Add New Customer" flat class="search-header">
                <VCardText :style="`background: url(${AppSearchHeaderBg});`">
                    <!-- 👉 Form -->
                    <VForm ref="refAddCustomerForm" v-model="isFormValid" @submit.prevent="onSubmit">
                        <VRow>
                            <!-- 👉 Name -->
                            <VCol cols="12">
                                <AppTextField v-model="fullName" :rules="[requiredValidator]" label="Full Name"
                                    placeholder="Full Name" />
                            </VCol>

                            <!-- 👉 Contact -->
                            <VCol cols="12">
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
                                        <label class="v-label" for="genderHorizontalIcons">Gender</label>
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

                            <VSpacer />

                            <VCardText class="d-flex justify-end flex-wrap gap-3">
                                <VBtn variant="tonal" color="secondary" @click="closeNavigationDrawer">
                                    Close
                                </VBtn>
                                <VBtn type="submit" class="me-3">
                                    {{ isUpdate ? 'Update' : 'Submit' }}
                                </VBtn>
                            </VCardText>
                        </VRow>
                    </VForm>
                </VCardText>
            </VCard>
        </VDialog>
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

.addCustomer {
    width: 50% !important;
}

.search-header {
    padding: 2rem !important;
    background-size: cover !important;
}

.search-header-input {
    border-radius: 0.25rem !important;
    border-radius: 0.375rem !important;
    background-color: rgb(var(--v-theme-surface));
    max-inline-size: 40.125rem !important;

    .v-field__prepend-inner {
        i {
            inset-block-start: 3px !important;

        }
    }
}

@media (max-width: 37.5rem) {
    .search-header {
        padding: 1.5rem !important;
    }
}
</style>
