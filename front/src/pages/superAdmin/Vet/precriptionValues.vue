<script setup>
import { ref, onMounted, watch } from "vue";
import axios from "axios";
import appConfig from "@/services/appConfig";

const moduleItems = ref([]);
const DYNAMIC_COMPONENTS = ref({});
const currentTab = ref(null);
const moduleFields = ref({});
const formData = ref({});
const refVForm = ref(null);
const prescriptionData = ref({ pet: null });
const petData = ref([]);


// Get token from storage
const accessToken = ref()

const rawToken = localStorage.getItem('accessToken');
if (!rawToken) {
  throw new Error('No access token found');
}

// Parse token (handle cases where it's stored as JSON string)
try {
  accessToken.value = JSON.parse(rawToken);
} catch (e) {
  accessToken.value = rawToken; // If it's not JSON, use directly
}

const fetchAllPets = async () => {
  try {
    const response = await axios.post(`/api/auth/Customer/Pet/fetchPetsOnly/`, {},
      {
        headers: {
          Authorization: `Bearer ${accessToken}`,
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
watch(fetchAllPets)

const fetchAllDynamicModules = async () => {
  try {
    const response = await axios.post(`/api/auth/SuperAdmin/module/fetchAll/`, { created_by: appConfig.USER_ID },
      {
        headers: {
          Authorization: `Bearer ${accessToken}`,
          "Content-Type": "application/json"
        }
      }

    );
    if (response.status === 200) {
      moduleItems.value = response.data.results;
      DYNAMIC_COMPONENTS.value = response.data.formatted_results || {};
      // Set the first available tab as the default
      const firstTab = moduleItems.value[0]?.id; // Now using module ID
      if (firstTab) {
        currentTab.value = firstTab;
      }
    }
  } catch (error) {
    console.log("Error fetching modules:", error);
  }
};

// Function to fetch fields for a single module by ID
const fetchFieldsByModule = async (moduleId) => {

  try {
    const response = await axios.post(`/api/auth/SuperAdmin/dynamic/property/fetchByModule/`, {
      module: moduleId,
      created_by: appConfig.USER_ID // Now sending module ID instead of name
    },
      {
        headers: {
          Authorization: `Bearer ${accessToken}`,
          "Content-Type": "application/json"
        }
      }
    );

    if (response.status === 200) {

      moduleFields.value[moduleId] = response.data.results.map((item) => ({
        ...item,
        key: item.name.toLowerCase().replace(/\s+/g, "_"),
      }));

      // Initialize form data for the module
      formData.value[moduleId] = {};
      moduleFields.value[moduleId].forEach((field) => {
        formData.value[moduleId][field.key] = "";
      });
    }
  } catch (error) {
    console.error(`Error fetching fields for module ID ${moduleId}:`, error);
  }
};

// Function to fetch all fields for the available module IDs
const fetchAllModuleFields = async () => {
  try {
    const moduleIds = moduleItems.value.map((item) => item.id); // Fetching module IDs
    await Promise.all(moduleIds.map((id) => fetchFieldsByModule(id)));

  } catch (error) {
    console.error("Error fetching all module fields:", error);
  }
};

// Fetch all modules on component mount
onMounted(async () => {
  await fetchAllDynamicModules();
  await fetchAllModuleFields(); // Ensure fields are fetched after modules
});

const onSubmitAll = async (moduleId) => {
  refVForm.value?.validate().then(async ({ valid }) => {
    if (valid) {

      const payload = {
        created_by: appConfig.USER_ID,
        module_id: moduleId,
        pet: prescriptionData.pet,
        values: moduleFields.value[moduleId]
          .map((field) => ({
            property: field.id,
            value: formData.value[moduleId][field.key],
          }))
          .filter((item) => item.value !== ""), // Exclude empty values
      };

      try {
        const response = await axios.post(`/api/auth/SuperAdmin/dynamic/value/create/`, payload,
          {
            headers: {
              Authorization: `Bearer ${accessToken}`,
              "Content-Type": "application/json"
            }
          }
        );
        if (response.status === 201) {
        }
      } catch (error) {
        console.error("Error submitting form:", error);
      }
    }
  });
};
</script>

<template>
  <div>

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
      <!-- Global Pet Selection -->


      <VDivider />

      <!-- Dynamic Modules -->
      <VForm ref="refVForm" @submit.prevent="onSubmitAll">
        <VCol v-for="(fields, moduleId) in moduleFields" :key="moduleId">
          <VCard>
            <VCardText>
              <VCardTitle>{{moduleItems.find((m) => m.id === moduleId)?.name || "Module"}}</VCardTitle>
              <VRow>
                <!-- Dynamic Input Fields for Each Module -->
                <VCol v-for="(field, index) in fields" :key="field.id"
                  :cols="Math.max(3, Math.min(Math.floor(12 / fields.length), 6))">
                  <AppTextField v-model="formData[moduleId][field.key]" :label="`${field.name} (${field.unit})`"
                    :type="field.input_type" outlined />
                </VCol>
              </VRow>
            </VCardText>

            <VDivider v-if="Object.keys(moduleFields).length > 1" />
          </VCard>
        </VCol>


        <!-- Submit Button at the End -->
        <VCol cols="12" class="mt-4 text-center">
          <VBtn type="submit" color="primary">Save All</VBtn>
        </VCol>
      </VForm>
    </VCard>

  </div>
</template>