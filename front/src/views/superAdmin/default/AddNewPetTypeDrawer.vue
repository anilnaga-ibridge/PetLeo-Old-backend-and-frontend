<script setup>
import axios from '@axios'
import avatar1 from '@images/avatars/avatar-14.png'
import {
    emailValidator,
    requiredValidator,
} from '@validators'
import { watch } from 'vue'
import { useRoute } from 'vue-router'
import { PerfectScrollbar } from 'vue3-perfect-scrollbar'


const options = ref({
    page: 1,
    itemsPerPage: 10,
    sortBy: [],
    groupBy: [],
    search: undefined,
})

const props = defineProps({
    isDrawerOpen: {
        type: Boolean,
        required: true,
    },
    petTypeData: {
        required: true,
        type: []
    }
})

const emit = defineEmits([
    'update:isDrawerOpen',
    'petTypeData,'
])


const route = useRoute()
const isFormValid = ref(false)
const refForm = ref()
const name = ref(props.propertyData ? props.propertyData.name : '')
const unit = ref(props.propertyData ? props.propertyData.unit : '')
const unitItems = ref([
    { title: 'Select Unit', value: null, disabled: true },
    {
        title: 'Celsius',
        value: 'celsius'
    },
    {
        title: 'Fahrenheit',
        value: 'fahrenheit',
    },
    {
        title: 'BPM (Beats Per Minute)',
        value: 'bpm',
    },
    {
        title: 'mmHg (Millimeter of Mercury)',
        value: 'mmHg',
    },
    {
        title: 'Breaths/Minute',
        value: 'breaths/minute',
    },
    {
        title: 'KG (Kilo Grams)',
        value: 'kg',
    },
    {
        title: 'Percentage (%)',
        value: 'percentage'
    },
    {
        title: 'Years',
        value: 'years',
    },
    {
        title: 'mg/dL (milligrams per deciliter)',
        value: 'mg/dL'
    },
    {
        title: 'mmol/L (millimoles per liter)',
        value: 'mmol/dL'
    },
    {
        title: 'NA (Not Applicable)',
        value: 'NA'
    }

]);
const input_type = ref(props.propertyData ? props.propertyData.input_type : '')
const description = ref(props.propertyData ? props.propertyData.description : '')
const module = ref(props.propertyData ? props.propertyData.module : '')
const moduleItems = ref([
    {
        title: "Vitals",
        value: "vitals"
    },
    {
        title: "Complaints/Symptoms",
        value: "complaints"
    },
    {
        title: "Medicine",
        value: "medicine"
    },
    {
        title: "Advice",
        value: "advice"
    },
    {
        title: "Diagnosis",
        value: "diagnosis"
    },
    {
        title: "Plan (Investigation)",
        value: "plan"
    },
    {
        title: "Vaccine",
        value: "vaccine"
    }
])

const userData = ref('')
const snacMsg = ref('')
const isSnackbarVisible = ref(false)
const snackbarColor = ref('success')
const isUpdate = ref(false)
const is_superadmin_registration = ref(true)


const checkEdit = () => {
    if (props.propertyData != null) {
        isUpdate.value = true;
    }
}

checkEdit();

userData.value = JSON.parse(localStorage.getItem('userData'))

// 👉 drawer close
const closeNavigationDrawer = () => {
    emit('update:isDrawerOpen', false)
    nextTick(() => {
        refForm.value?.reset()
        refForm.value?.resetValidation()
    })
}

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


const onSubmit = () => {
    refForm.value?.validate().then(async ({ valid }) => {
        if (valid) {
            emit('propertyData', {
                name: name.value,
            })

            try {
                if (!isUpdate.value) {
                    const response = await axios.post(`/api/auth/dynamic-pet/type/create/`, {
                        name: name.value,
                    }, 
                {
                    headers: {
                        Authorization: `Bearer ${accessToken}`,
                        "Content-Type": "application/json"
                    }
                }
                );
                    if (response.status == 201) {
                        handleResponseSuccess(response)
                        closeNavigationDrawer()
                    }
                } else {
                    await updateOnSubmit()
                }
            } catch (error) {
                handleResponseError(error)
            }
        }
    })
}

const updateOnSubmit = async () => {
    try {
        const response = await axios.post(`/api/auth/dynamic-pet/type/upddate/?id=${props.petTypeData.id}`, {
            name: name.value,
        },
    {
        headers: {
            Authorization: `Bearer ${accessToken}`,
            "Content-Type": "application/json"
        }
    }
    )
        if (response.status === 200) {
            handleResponseSuccess(response)
            isUpdate.value = false
            closeNavigationDrawer()
        }
    } catch (error) {
        handleResponseError(error)
        console.log(error);

    }
}

const handleDrawerModelValueUpdate = val => {
    emit('update:isDrawerOpen', val)
}
</script>

<template>
    <section>
        <VDialog v-model="props.isDrawerOpen" max-width="400" max-height="500" persistent>
            <DialogCloseBtn @click="closeNavigationDrawer" />
            <VCard flat>
                <VCardText>

                    <!-- 👉 Form -->
                    <VForm ref="refForm" v-model="isFormValid" @submit.prevent="onSubmit">
                        <VRow>
                            <!-- 👉 Property name -->
                            <VCol cols="12">
                                <AppTextField v-model="name" :rules="[requiredValidator]" label="Pet Type" />
                            </VCol>


                            <!-- 👉 Submit and Cancel -->
                            <VCol cols="12">
                                <VBtn type="submit" class="me-3">
                                    {{ isUpdate ? 'Update' : 'Submit' }}
                                </VBtn>
                                <VBtn type="reset" variant="tonal" color="secondary" @click="closeNavigationDrawer">
                                    Cancel
                                </VBtn>
                            </VCol>
                            <VSnackbar v-model="isSnackbarVisible" timeout="3000" :color="snackbarColor">
                                <div class="text-center">
                                    {{ snacMsg }}
                                </div>
                            </VSnackbar>
                        </VRow>
                    </VForm>
                </VCardText>
            </VCard>
        </VDialog>
    </section>

</template>
