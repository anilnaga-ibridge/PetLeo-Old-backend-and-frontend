<script setup>
import axios from "axios";
import { ref, watch } from "vue";

const snacMsg = ref('')
const isSnackbarVisible = ref(false)
const snackbarColor = ref('success')

const fields = ref([]);
// const formData = ref({});
const petData = ref()
const refVForm = ref();
const isUpdate = ref(false)
const prescriptionData = ref({
    pet: '',
    values: []

})
const moduleItems = ref([])
const DYNAMIC_COMPONENTS = ref([])
const currentTab = ref(null)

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

const fetchAllPets = async () => {
    try {
        const response = await axios.post(`/api/auth/Customer/Pet/fetchPetsOnly/`, {},
            {
                headers: {
                    Authorization: `Bearer ${accessToken.value}`,
                    "Content-Type": "application/json"
                }
            }
        )
        if (response.status === 200) {
            petData.value = response.data.pets
        }
    } catch (error) {
        console.log(error);

    }

}


const fetchAllDynamicModules = async () => {
    try {
        const response = await axios.post(`/api/auth/SuperAdmin/module/fetchAll/`, { created_by: appConfig.USER_ID },
            {
                headers: {
                    'Authorization': `Bearer ${accessToken}`,
                    'Content-Type': 'application/json'
                }
            }
        )
        if (response.status === 200) {
            moduleItems.value = response.data.results

            DYNAMIC_COMPONENTS.value = response.data.formatted_results || {}

            // Set the first available tab as the default
            const firstTab = Object.keys(DYNAMIC_COMPONENTS.value)[0];
            if (firstTab) {
                currentTab.value = firstTab;
            }

        }
    } catch (error) {
        console.log(error);

    }
}
onMounted(fetchAllDynamicModules);

const fieldss = ref([])
const formData = ref(DYNAMIC_COMPONENTS.value)
const moduleFields = ref(DYNAMIC_COMPONENTS.value)

// const formData = ref({
//     vitals: {},
//     complaints: {},
//     diagnosis: {},
//     medicine: {},
//     vaccine: {},
//     advice: {},
//     plan: {},
// });

// const moduleFields = ref({
//     vitals: [],
//     complaints: [],
//     diagnosis: [],
//     medicine: [],
//     vaccine: [],
//     advice: [],
//     plan: [],
// });

// List of modules to fetch fields for
const modules = Object.keys(moduleFields.value);

// Function to fetch fields for a single module
const fetchFieldsByModule = async (module) => {
    try {
        const response = await axios.post(`/api/auth/SuperAdmin/dynamic/property/fetchByModule/`, {
            module: module,
            created_by: appConfig.USER_ID
        },
            {
                headers: {
                  'Authorization': `Bearer ${accessToken}`,
                  'Content-Type': 'application/json'
                }
              }
        );

        if (response.status === 200) {
            moduleFields.value[module] = response.data.results.map((item) => ({
                ...item,
                key: item.name.toLowerCase().replace(/\s+/g, "_"),
            }));

            // Initialize form data for the module
            formData.value[module] = {};
            moduleFields.value[module].forEach((field) => {
                formData.value[module][field.key] = "";
            });
        }
    } catch (error) {
        console.error(`Error fetching ${module} fields:`, error);
    }
};

// Function to fetch all fields in parallel
const fetchAllModuleFields = async () => {
    try {
        await Promise.all(modules.map(module => fetchFieldsByModule(module)));
    } catch (error) {
        console.error("Error fetching all module fields:", error);
    }
};

// Call function on component mount
onMounted(() => {
    fetchAllModuleFields();
});

watch([fetchAllModuleFields, fetchAllPets]); // Ensure this watches correct reactive values


const onSubmitAll = async (module) => {
    refVForm.value?.validate().then(async ({ valid }) => {
        if (valid) {
            //     const payload = {
            //         module: module,
            //         pet: prescriptionData.value.pet,
            //         values: moduleFields.value[module]
            //             .map(field => ({
            //                 property: field.id, 
            //                 value: formData.value[module][field.key] 
            //             }))
            //             .filter(item => item.value !== ""), // Exclude empty values
            //     };

            //     try {
            //         const response = await axios.post(`/api/auth/SuperAdmin/dynamic/value/create/`, payload);
            //         if (response.status === 201) {
            //             handleResponseSuccess(response);
            //         }
            //     } catch (error) {
            //         handleResponseError(error);
            //     }
            // }
        }
    })
};

</script>

<template>
    <div>
        <!-- Global Pet Selection -->
        <VCard>
            <VCardTitle>Select Patient (Pet)</VCardTitle>
            <VCardText>
                <VRow>
                    <VCol cols="12">
                        <AppSelect v-model="prescriptionData.pet" :items="petData" item-title="petName" item-value="id"
                            label="Select Patient (Pet)" />
                    </VCol>
                </VRow>
            </VCardText>
        </VCard>

        <VDivider />

        <!-- Dynamic Modules -->
        <VForm ref="refVForm" @submit.prevent="onSubmitAll">
            <VCard v-for="(fields, module) in moduleFields" :key="module">
                <!-- <h4>{{fields, module }}</h4> -->
                <VCardText>
                    <VCardTitle>{{ module.charAt(0).toUpperCase() + module.slice(1) }}</VCardTitle>
                    <VRow>
                        <!-- Dynamic Input Fields for Each Module -->
                        <VCol v-for="(field, index) in fields" :key="field.id"
                            :cols="Math.max(3, Math.min(Math.floor(12 / fields.length), 6))">
                            <AppTextField v-model="formData[module][field.key]"
                                :label="`${field.name} (${field.unit})`" :type="field.input_type" outlined />
                        </VCol>
                    </VRow>
                </VCardText>

                <VDivider v-if="Object.keys(moduleFields).length > 1" />
            </VCard>

            <!-- Submit Button at the End -->
            <VCol cols="12" class="mt-4 text-center">
                <VBtn type="submit" color="primary">Save All</VBtn>
            </VCol>
        </VForm>
    </div>
</template>



<!-- <template>
    <div>
        <VCard v-for="(fields, module) in moduleFields" :key="module">
            <VCardTitle>{{ module.charAt(0).toUpperCase() + module.slice(1) }}</VCardTitle>
            <VCardText>
                <VForm ref="refVForm" @submit.prevent="onSubmit(module)">
                    <VRow>
                        <VCol cols="12">
                            <AppSelect 
                                v-model="prescriptionData.pet" 
                                :items="petData" 
                                item-title="petName" 
                                item-value="id"
                                label="Select Patient (Pet)" 
                            />
                        </VCol>

                        <VCol v-for="(field, index) in fields" 
                            :cols="Math.max(3, Math.min(Math.floor(12 / fields.length), 6))" 
                            :key="field.id">
                            <AppTextField
                                v-model="formData[module][field.key]"
                                :label="`${field.name} (${field.unit})`"
                                :type="field.input_type"
                                outlined
                            />
                        </VCol>

                        <VCol cols="12">
                            <VBtn type="submit">Save {{ module }}</VBtn>
                        </VCol>
                    </VRow>
                </VForm>
            </VCardText>
        </VCard>
    </div>
</template> -->


<!-- <template>
    <div>
        <VCard>
            <VCardTitle>Vitals</VCardTitle>
            <VCardText>
                <VForm ref="refVForm" @submit.prevent="onSubmit">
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
</template> -->