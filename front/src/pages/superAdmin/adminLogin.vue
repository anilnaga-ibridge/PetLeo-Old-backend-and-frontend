<script setup>
import { useAppAbility } from '@/plugins/casl/useAppAbility'
import axios from '@axios'

import AuthProvider from '@/views/pages/authentication/AuthProvider.vue'
import { VNodeRenderer } from '@layouts/components/VNodeRenderer'
import { themeConfig } from '@themeConfig'

const form = ref({
    email: 'test669922@gmail.com',
    password: 'superpassword',
    remember: false,
})
const refVForm = ref()
const isSnackbarVisible = ref(false)
const snacMsg = ref('')
const snackbarColor = ref('success')

const isPasswordVisible = ref(false)
const route = useRoute()
const ability = useAppAbility()
const router = useRouter()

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


const SuperAdminLogin = async () => {
    await axios.post(`/api/auth/SuperAdmin/login/`, {
        email: form.value.email,
        password: form.value.password,
    }, console.log('form.value.email, form.value.password', form.value.email, form.value.password)
    ).then(r => {
        console.log("hhhh", r);

        if (r.status === 200) {
            handleResponseSuccess(r)
            const { userData, userAbilities, accessToken } = r.data
            console.log('userData:', r.data);


            localStorage.setItem('userData', JSON.stringify(userData))
            localStorage.setItem('accessToken', JSON.stringify(accessToken))
            localStorage.setItem('userAbilities', JSON.stringify(userAbilities))
            ability.update(userAbilities)

            // router.push({ name: 'dashboards-analytics' })
            router.replace(route.query.to ? String(route.query.to) : '/')
        }
    }).catch(e => {
        // console.log(e);
        handleResponseError(e)
    })
}

const onSubmit = () => {
    refVForm.value?.validate().then(({ valid: isValid }) => {
        if (isValid)
            SuperAdminLogin()
    })
}
</script>


<template>
    <h1>superAdmin</h1>
    <div class="auth-wrapper d-flex align-center justify-center pa-4">
        <div class="position-relative my-sm-16">
            <!-- 👉 Auth Card -->
            <VCard class="auth-card pa-4" max-width="448">
                <VCardItem class="justify-center">
                    <template #prepend>
                        <div class="d-flex">
                            <VNodeRenderer :nodes="themeConfig.app.logo" />
                        </div>
                    </template>

                    <VCardTitle class="font-weight-bold text-capitalize text-h5 py-1">
                        {{ themeConfig.app.title }}
                    </VCardTitle>
                </VCardItem>

                <VCardText class="pt-1">
                    <h5 class="text-h5 mb-1">
                        Welcome to <span class="text-capitalize">{{ themeConfig.app.title }}</span>! 👋🏻
                    </h5>
                    <p class="mb-0">
                        Please sign-in to your account and start the adventure
                    </p>
                </VCardText>

                <VCardText>
                    <VForm ref="refVForm" @submit.prevent="onSubmit">
                        <VRow>
                            <!-- email -->
                            <VCol cols="12">
                                <AppTextField v-model="form.email" autofocus label="Email" type="email" />
                            </VCol>

                            <!-- password -->
                            <VCol cols="12">
                                <AppTextField v-model="form.password" label="Password"
                                    :type="isPasswordVisible ? 'text' : 'password'"
                                    :append-inner-icon="isPasswordVisible ? 'tabler-eye-off' : 'tabler-eye'"
                                    @click:append-inner="isPasswordVisible = !isPasswordVisible" />

                                <!-- remember me checkbox -->
                                <div class="d-flex align-center justify-space-between flex-wrap mt-2 mb-4">
                                    <VCheckbox v-model="form.remember" label="Remember me" />

                                    <RouterLink class="text-primary ms-2 mb-1"
                                        :to="{ name: 'superAdmin-forgot-password-v1' }">
                                        Forgot Password?
                                    </RouterLink>
                                </div>

                                <!-- login button -->
                                <VBtn block type="submit">
                                    Login
                                </VBtn>
                            </VCol>

                            <!-- create account -->
                            <VCol cols="12" class="text-center text-base">
                                <span>New on our platform?</span>
                                <RouterLink class="text-primary ms-2"
                                    :to="{ name: 'pages-authentication-register-v1' }">
                                    Create an account
                                </RouterLink>
                            </VCol>

                            <VCol cols="12" class="d-flex align-center">
                                <VDivider />
                                <span class="mx-4">or</span>
                                <VDivider />
                            </VCol>

                            <!-- auth providers -->
                            <VCol cols="12" class="text-center">
                                <AuthProvider />
                            </VCol>
                        </VRow>
                    </VForm>
                </VCardText>
            </VCard>
        </div>
    </div>
    <VSnackbar v-model="isSnackbarVisible" timeout="3000" :color="snackbarColor" location="bottom start"
        transition="scroll-y-reverse-transition">
        <div class="text-center">
            {{ snacMsg }}
        </div>
        <template #actions>
            <VBtn style="background-color: aliceblue !important;" color="primary" @click="isSnackbarVisible = false">
                Close
            </VBtn>
        </template>
    </VSnackbar>
</template>

<route lang="yaml">
    meta:
      layout: blank
      action: read
      subject: Auth
      redirectIfLoggedIn: true
    </route>