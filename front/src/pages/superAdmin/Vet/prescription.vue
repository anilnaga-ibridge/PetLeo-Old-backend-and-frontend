<script setup>
import { ref, onMounted, computed } from "vue";
import axios from "axios";
import appConfig from "@/services/appConfig";
import { fetchAllVeterinarians } from "@/apiServices/Veterinary/api";

const refVForm = ref(null);
const formData = ref({});
const prescriptionData = ref({
    pet: null,
    doctor: null,
    bp: "",
    weight: "",
    temp: "",
    modules: []
});
const petData = ref([]);
const doctorItems = ref([]);
const overallModules = ref([]);
const searchText = ref({});
const moduleMeta = ref({}); // ✅ Store module name by ID
const isSuccessDialogVisible = ref(false);
const prescription = ref();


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

const fetchAllValues = async () => {

    try {
        const response = await axios.post(`/api/auth/SuperAdmin/dynamic/table/identities/fetchAll/?created_by=${appConfig.USER_ID}`,
            {},
            {
                headers: {
                    'Authorization': `Bearer ${accessToken}`,
                    'Content-Type': 'application/json'
                }
            }
        );

        if (response.status === 200) {
            overallModules.value = response.data;

            response.data.forEach((moduleItem) => {
                const moduleId = moduleItem.module.id;
                const moduleName = moduleItem.module.name;

                // Store module name
                moduleMeta.value[moduleId] = moduleName;

                // Initialize search and form
                if (!searchText.value[moduleId]) searchText.value[moduleId] = "";
                if (!formData.value[moduleId]) {
                    formData.value[moduleId] = {
                        text_output: "",
                        template_name: moduleName,
                    };
                }
            });
        }
    } catch (error) {
        console.error("Error fetching modules:", error);
    }
};

// ✅ Always include all modules
const groupedModules = computed(() => {
    const result = {};

    overallModules.value.forEach((moduleItem) => {
        const moduleId = moduleItem.module.id;

        if (!result[moduleId]) result[moduleId] = [];

        if (Array.isArray(moduleItem.records)) {
            moduleItem.records.forEach((record) => {
                const identifiers = Object.values(record)
                    .filter((f) => f.is_identifier)
                    .map((f) => f.value);

                if (identifiers.length > 0) {
                    result[moduleId].push({
                        text: identifiers.join(", "),
                    });
                }
            });
        }
    });

    return result;
});

const filteredModuleTemplates = (moduleId) => {
    const query = searchText.value[moduleId]?.toLowerCase() || "";
    return groupedModules.value[moduleId]?.filter((item) =>
        item.text.toLowerCase().includes(query)
    ) || [];
};

const appendToTextBox = (moduleId, text) => {
    if (!formData.value[moduleId]) {
        formData.value[moduleId] = { text_output: "", template_name: moduleMeta.value[moduleId] };
    }
    const existing = formData.value[moduleId].text_output || "";
    const separator = existing ? "\n" : "";
    formData.value[moduleId].text_output = existing + separator + text;
};
const clearTextBox = (moduleId) => {
    if (formData.value[moduleId]) {
        formData.value[moduleId].text_output = ''
    }
}

const submitPrescription = async () => {
    const payload = {
        patient: prescriptionData.value.pet,
        attending_doctor: prescriptionData.value.doctor,
        temperature: prescriptionData.value.temp,
        weight: prescriptionData.value.weight,
        blood_pressure: prescriptionData.value.bp,
        modules: []
    };

    for (const [moduleId, moduleData] of Object.entries(formData.value)) {
        if (moduleData.text_output.trim()) {
            payload.modules.push({
                module_key: moduleData.template_name,
                selected_values: {
                    text: moduleData.text_output.trim()
                }
            });
        }
    }

    try {
        const response = await axios.post("/api/auth/prescription/create/", payload,
            {
                headers: {
                    'Authorization': `Bearer ${accessToken}`,
                    'Content-Type': 'application/json'
                }
            }
        );
        if (response.status === 201 || response.status === 200) {
            console.log("Prescription saved:", response.data);
            isSuccessDialogVisible.value = true;

            // ✅ Reset prescriptionData
            prescriptionData.value = {
                pet: null,
                doctor: null,
                bp: "",
                temp: "",
                weight: "",
            };

            // ✅ Reset formData text_output
            for (const moduleId in formData.value) {
                formData.value[moduleId].text_output = "";
            }

            // ✅ Optional: reset form UI
            if (refVForm.value?.reset) {
                refVForm.value.reset();
            }

            // Optional: Clear final generated object
            prescription.value = null;
        }
    } catch (error) {
        handleResponseError(error)
        // console.error("Error saving prescription:", error.response?.data || error.message);
    }
};

const generateFinalPrescription = () => {
    const combinedData = Object.entries(formData.value)
        .map(([moduleId, item]) => ({
            NAME: item.template_name,
            DATA: item.text_output.split("\n").map((line) => line.trim()).filter(Boolean),
        }))
        .filter((item) => item.DATA.length > 0);

    prescription.value = combinedData;
    console.log("Final Prescription:", prescription.value);
};

const fetchAllPets = async () => {
    try {
        const response = await axios.post(`/api/auth/Customer/Pet/fetchPetsOnly/`, {},
            {
                headers: {
                    'Authorization': `Bearer ${accessToken}`,
                    'Content-Type': 'application/json'
                }
            }
        );
        if (response.status === 200) petData.value = response.data.pets;
    } catch (error) {
        console.log(error);
    }
};

const fetchAllDoctors = async () => {
    try {
        const response = await fetchAllVeterinarians(appConfig.USER_ID);
        if (response.status === 200) {
            doctorItems.value = response.data.veterinarians;

        }
    } catch (error) {
        console.log(error);
    }
};

onMounted(async () => {
    await fetchAllPets();
    await fetchAllDoctors();
    await fetchAllValues();
});

</script>

<template>
    <section>
        <div>
            <VCard>
                <VRow class="12">
                    <VCol class="6">
                        <VCardText>
                            <VRow>
                                <VCol cols="12">
                                    <AppSelect v-model="prescriptionData.pet" :items="petData" item-title="petName"
                                        item-value="id" label="Select Patient (Pet)" />
                                </VCol>
                            </VRow>
                        </VCardText>
                    </VCol>

                    <VCol class="6">
                        <VCardText>
                            <VRow>
                                <VCol cols="12">
                                    <AppSelect v-model="prescriptionData.doctor" :items="doctorItems"
                                        item-title="fullName" item-value="id" label="Select Doctor" />
                                </VCol>
                            </VRow>
                        </VCardText>
                    </VCol>
                </VRow>

                <VDivider />

                <VForm ref="refVForm" @submit.prevent="submitPrescription">
                    <VCard>
                        <VCardTitle>Vitals</VCardTitle>
                        <VRow cols="12" style="margin: 3px">
                            <VCol cols="4">
                                <AppTextField label="Temperature(F)" v-model="prescriptionData.temp" />
                            </VCol>
                            <VCol cols="4">
                                <AppTextField label="Weight(kg)" v-model="prescriptionData.weight" />
                            </VCol>
                            <VCol class="4">
                                <AppTextField label="BP(mmHg)" v-model="prescriptionData.bp" />
                            </VCol>
                        </VRow>
                    </VCard>

                    <!-- Render modules -->
                    <VCol v-for="(templates, moduleId) in groupedModules" :key="moduleId">
                        <VCard class="mb-6">
                            <VCardText>
                                <VRow class="12" max-width="275px">
                                    <!-- LEFT COLUMN -->
                                    <VCol cols="3">
                                        <!-- ✅ Show actual module name -->
                                        <span style="color: rgb(115 103 238)">{{ moduleMeta[moduleId] || 'Module'
                                            }}</span>
                                        <div class="rounded-lg" style="border: 1px solid #00000029; overflow: hidden;">
                                            <VTextField v-model="searchText[moduleId]" label="Search templates"
                                                prepend-inner-icon="mdi-magnify" dense hide-details class="pa-2 ma-0"
                                                style="border-bottom: none;" />

                                            <VList density="compact" nav class="pa-0 ma-0 template-list-box">
                                                <VListItem v-for="(item, idx) in filteredModuleTemplates(moduleId)"
                                                    :key="idx" @click="appendToTextBox(moduleId, item.text)"
                                                    class="px-4 template-item"
                                                    :class="{ 'border-b': idx !== filteredModuleTemplates(moduleId).length - 1 }"
                                                    style="border-color: #E0E0E0;">
                                                    <VListItemTitle>{{ item.text }}</VListItemTitle>
                                                </VListItem>

                                                <VListItem v-if="filteredModuleTemplates(moduleId).length === 0">
                                                    <VListItemTitle class="text-disabled">No templates found
                                                    </VListItemTitle>
                                                </VListItem>
                                            </VList>
                                        </div>
                                    </VCol>

                                    <!-- RIGHT COLUMN -->
                                    <VCol cols="9" style="padding-top: 35px !important;" class="textarea-scroll">
                                        <VTextarea v-model="formData[moduleId].text_output"
                                            :label="'Write ' + (moduleMeta[moduleId] || 'Module')" rows="8" outlined
                                            clearable clear-icon="mdi-close" />
                                    </VCol>
                                </VRow>
                            </VCardText>
                        </VCard>
                    </VCol>
                    <VCol cols="12" class="text-center mt-4">
                        <VBtn type="submit" color="primary">Save All</VBtn>
                        <VBtn class="ml-4" @click="generateFinalPrescription" color="success">Generate Prescription
                        </VBtn>
                    </VCol>
                </VForm>
            </VCard>
        </div>
        <VDialog v-model="isSuccessDialogVisible" max-width="400">
            <VCard>
                <VCardTitle class="text-h6">Success</VCardTitle>
                <VCardText>Prescription has been successfully saved!</VCardText>
                <VCardActions>
                    <VSpacer />
                    <VBtn color="primary" @click="isSuccessDialogVisible = false">OK</VBtn>
                </VCardActions>
            </VCard>
        </VDialog>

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

    </section>



</template>

<style scoped>
.template-item {
    cursor: pointer !important;
    transition: background-color 0.2s ease !important;
}

.template-item:hover {
    background-color: #f5f5f5 !important;
}

.template-list-box {
    max-height: 145px !important;
    overflow-y: auto !important;
    padding: 4px !important;
}

.textarea-scroll {
    overflow-y: auto !important;
    padding-right: 4px !important;
}
</style>
