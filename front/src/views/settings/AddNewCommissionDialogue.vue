<script setup>
import { requiredValidator } from '@/@core/utils/validators';
import axios from '@axios';
import { ref, watch } from 'vue';


const props = defineProps({
    isDrawerOpen: {
        type: Boolean,
        required: true,
    },
    userData: {
        type: Object,
        required: false,
        default: () => ({}),
    },
    userId: {
        required: true,
        type: String
    },
    isUpdate: {
        required: false,
        type: Boolean,
        default: false
    }
})

const emit = defineEmits(['close-dialog'])

const isDialogVisible = ref(props.isDrawerOpen)
watch(
    () => props.isDrawerOpen,
    (newVal) => {
        isDialogVisible.value = newVal
    }
)

const closeDialog = () => {
    isDialogVisible.value = false
    emit('close-dialog')  // Notify parent of dialog closure
}

const saveData = () => {
    // Add any save logic here
    closeDialog()  // Close dialog after saving
}

const snacMsg = ref('')
const isSnackbarVisible = ref(false)
const snackbarColor = ref('success')

const isFormValid = ref(false)
const refForm = ref()

const isUpdate = ref()

const checkEdit = () => {
    if (props.isUpdate) {
        isUpdate.value = true;
    }
}
checkEdit()


const title = ref(props.userData ? props.userData.title : '')
const type = ref(props.userData ? props.userData.type : '')
const commission_value = ref(props.userData ? props.userData.commission_value : '')
const commissionType = ref(props.userData ? props.userData.commissionType : '')
const commissionTypeItems = ['Percentage', 'Fixed']
const typeItems = ['Service', 'Product']

// Method to format the commission value for display
const formatCommissionValue = (data) => {
    if (data === 'Percentage') {
        return `${data}%`
    }
    return data;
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
            emit('userData', {
                title: title.value,
                type: type.value,
                commission_value: commission_value.value,
                commissionType: commissionType.value,
            })

            if (!isUpdate.value) {

                await axios.post(`/api/auth/Settings/Commission/add/?userId=${props.userId}`, {
                    title: title.value,
                    type: type.value,
                    commission_value: commission_value.value,
                    commissionType: commissionType.value,
                },
                    {
                        headers: {
                            Authorization: `Bearer ${accessToken}`,
                            "Content-Type": "application/json",
                        }
                    }
                ).then((response) => {
                    if (response.status === 201) {
                        snacMsg.value = 'Commission added successfully.'
                        snackbarColor.value = 'success'
                        isUpdate.value = false
                        closeDialog()
                        // closeNavigationDrawer()
                        // isAddNewUserDrawerVisible.value = true;
                    }
                }).catch((e) => {
                    console.error(e);
                    handleResponseError(e);
                })
            } else {
                await onUpdatePet()
            }
        }
    })
}

const onUpdatePet = async () => {

    try {
        const response = await axios.post(`/api/auth/Settings/Commission/update/?pk=${props.userData.id}&userId=${props.userId}`, {
            title: title.value,
            type: type.value,
            commission_value: commission_value.value,
            commissionType: commissionType.value,
        },
            {
                headers: {
                    Authorization: `Bearer ${accessToken}`,
                    "Content-Type": "application/json",
                }
            }
        )
        if (response.status === 200) {
            snacMsg.value = 'Commission details updated successfully.'
            isSnackbarVisible.value = true
            snackbarColor.value = 'success'
            isUpdate.value = false
            closeDialog()
        }
    } catch (error) {
        handleResponseError(error)
    }
}

const handleResponseError = (error) => {
    console.error(error)
    const status = error.response?.data?.status
    snacMsg.value = error.response?.data?.error || 'An error occurred'
    isSnackbarVisible.value = true
    snackbarColor.value = 'error'
}

</script>

<template>
    <section>
        <VDialog persistent :model-value="isDialogVisible" max-width="500" max-height="510"
            @update:model-value="closeDialog">
            <!-- Dialog close button -->
            <DialogCloseBtn @click="closeDialog" />

            <!-- Dialog Content -->
            <VCard title="Add Commission">
                <VCardText>
                    <VForm ref="refForm" @submit.prevent="onSubmit">
                        <VRow>
                            <VCol cols="12">
                                <AppTextField v-model="title" label="Title" :rules="[requiredValidator]" />
                            </VCol>
                            <VCol cols="12">
                                <AppSelect v-model="type" label="Type" :items="typeItems"
                                    :rules="[requiredValidator]" />
                            </VCol>
                            <VCol cols="12">
                                <AppTextField v-model="commission_value" label="Commission Value" persistent-hint
                                    :rules="[requiredValidator]" />
                            </VCol>
                            <VCol cols="12">
                                <AppSelect v-model="commissionType" label="Commission Type"
                                    placeholder="Commission Type" :rules="[requiredValidator]"
                                    :items="commissionTypeItems" />
                            </VCol>
                        </VRow>

                        <VCardText class="d-flex justify-end flex-wrap gap-3">
                            <VBtn type="reset" variant="tonal" color="secondary" @click="closeDialog">
                                Close
                            </VBtn>
                            <VBtn type="submit" class="me-3">
                                {{ isUpdate ? 'Update' : 'Submit' }}
                            </VBtn>
                        </VCardText>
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

<style>
.styleDialogue {
    max-height: 500px;
    margin-bottom: 6px;
}
</style>