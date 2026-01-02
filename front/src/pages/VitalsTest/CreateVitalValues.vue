<script setup>
import axios from "axios";
import { ref, watch } from "vue";

const snacMsg = ref('')
const isSnackbarVisible = ref(false)
const snackbarColor = ref('success')

const fields = ref([]);
const formData = ref({});
const petData = ref()
const refVForm = ref();
const isUpdate = ref(false)
const prescriptionData = ref({

    pet: '',
    values: []

})

// watch(prescriptionData.value, (newValue, oldValue) => {
//     console.log('prescriptionData', prescriptionData.value);

// })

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

const fetchAllPets = async () => {
    try {
        const response = await axios.post(`/api/auth/Customer/Pet/fetchPetsOnly/`)
        if (response.status === 200) {
            petData.value = response.data.pets

        }
    } catch (error) {
        console.log(error);

    }

}

const fetchVitalPropertyFields = async () => {
    try {
        const response = await axios.post(`/api/auth/SuperAdmin/vitals/property/fetchAll/`)
        if (response.status === 200) {
            fields.value = response.data.results.map((item) => ({
                ...item,
                key: item.name.toLowerCase().replace(/\s+/g, "_"), // Convert to lowercase and replace spaces with underscores
            }))

            // Initialize formData
            fields.value.forEach((field) => {
                formData.value[field.key] = "";
            });
        }
    } catch (error) {

    }
}

watch([fetchVitalPropertyFields, fetchAllPets])

const onSubmit = async () => {
    refVForm.value?.validate().then(async ({ valid }) => {
        if (valid) {
            // Prepare payload with the correct structure
            const payload = {
                pet: prescriptionData.value.pet,
                values: fields.value
                    .map(field => ({
                        property: field.id, // Use the field ID as property
                        value: formData.value[field.key] // Get the value from formData
                    }))
                    .filter(item => item.value !== ""), // Exclude empty values
            };

            if (!isUpdate.value) {
                await axios.post(`/api/auth/SuperAdmin/vitals/value/create/`, payload)
                    .then((response) => {
                        if (response.status === 201) {
                            handleResponseSuccess(response);
                            isUpdate.value = false;
                            closeNavigationDrawer();
                        }
                    })
                    .catch((e) => {
                        console.error(e);
                        handleResponseError(e);
                    });
            } else {
                await onUpdateServiceFacility();
            }
        }
    });
};

</script>

<template>
    <div>
        <VCard>
            <VCardTitle>Vitals</VCardTitle>
            <VCardText>
                <VForm ref="refVForm" @submit.prevent="onSubmit">
                    <!-- Dynamic Input Fields for Vital Properties -->
                    <VRow cols="12">
                        <VCol cols="12">
                            <AppSelect v-model="prescriptionData.pet" :items="petData" item-title="petName" item-value="id"
                                label="Select Patient (Pet)" />
                        </VCol>
                        <VCol :cols="Math.max(3, Math.min(Math.floor(12 / fields.length), 6))" v-for="(field, index) in fields" :key="field.id">
                            <AppTextField v-model="formData[field.key]" :label="`${field.name} (${field.unit})`"
                                :type="field.input_type" outlined />
                        </VCol>
                        <VCol cols="12">
                            <VBtn type="submit">Save</VBtn>
                        </VCol>
                    </VRow>
                </VForm>
            </VCardText>
        </VCard>
        <VSnackbar v-model="isSnackbarVisible" timeout="1000" :color="snackbarColor" location="bottom start"
            transition="scroll-y-reverse-transition">
            <div class="text-center">
                {{ snacMsg }}
            </div>
            <template #actions>
                <VBtn style="background-color: aliceblue !important;" color="primary"
                    @click="isSnackbarVisible = false">
                    Close
                </VBtn>
            </template>
        </VSnackbar>
    </div>
</template>