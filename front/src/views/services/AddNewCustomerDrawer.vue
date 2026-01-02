<script setup>
import {
    emailValidator,
    mobileNumberValidator,
    requiredValidator
} from '@validators';
import axios from 'axios';
import { PerfectScrollbar } from 'vue3-perfect-scrollbar';

const props = defineProps({
    isAddUserDrawerOpen: {
        type: Boolean,
        required: true,
    },
    userData: {
        required: true,
        type: String,
    },
    userId: {
        required: true,
        type: String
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
                    Authorization: `Bearer ${accessToken}`,
                    "Content-Type": "application/json"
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
                    Authorization: `Bearer ${accessToken}`,
                    "Content-Type": "application/json"
                }
            }
        )
        if (response.status === 200) {
            snacMsg.value = 'Customer details updated successfully.'
            // isSnackbarVisible.value = true
            snackbarColor.value = 'success'
            isUpdate.value = false
            closeNavigationDrawer()
        }
    } catch (error) {
        handleResponseError(error)
    }
}

const handleDrawerModelValueUpdate = val => {
    emit('update:isAddUserDrawerOpen', val)
    closeNavigationDrawer();
}
</script>

<template>
    <section>
        <VNavigationDrawer persistent location="end" class="scrollable-content addCustomer"
            :model-value="props.isAddUserDrawerOpen" @update:model-value="handleDrawerModelValueUpdate">
            <!-- 👉 Title -->
            <AppDrawerHeaderSection title="Create Customer" @cancel="closeNavigationDrawer" />

            <PerfectScrollbar :options="{ wheelPropagation: false }">
                <VCard flat>
                    <VCardText>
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
                                <!-- 👉 Password -->
                                <!-- <VCol cols="12">
                                <AppTextField v-model="password" type="password" label="Password"
                                    placeholder="Your Password" persistent-placeholder
                                    :rules="[requiredValidator, passwordValidator]" autocomplete="on" />
                            </VCol> -->
                                <!-- 👉 Confirm Password -->

                                <!-- <VCol cols="12">
                                <AppTextField v-model="confirmPassword" type="password" label="Confirm Password"
                                    placeholder="Confirm Password" persistent-placeholder
                                    :rules="[requiredValidator, confirmedValidator(confirmPassword, password)]"
                                    autocomplete="on" />
                            </VCol> -->
                                <!-- 👉 Gender -->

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

.addCustomer {
    width: 50% !important;
}
</style>
