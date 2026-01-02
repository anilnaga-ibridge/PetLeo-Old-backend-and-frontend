<script setup>
import { ref, onMounted, watch } from "vue";
import axios from "axios";
import appConfig from "@/services/appConfig";
import VeterinarianList from "@/pages/services/Veterinary/veterinarianList.vue";
import { fetchAllVeterinarians } from "@/apiServices/Veterinary/api";
const moduleItems = ref([]);
const DYNAMIC_COMPONENTS = ref({});
const currentTab = ref(null);
const moduleFields = ref({});
const formData = ref({});
const refVForm = ref(null);
const prescription = ref();
const prescriptionData = ref({
    pet: null,
    doctor: null,
    bp: "",
    weight: "",
    temp: "",
    complaints: [],
    history: "",
    diagnosis: "",
    plan: "",
});
const petData = ref([]);
const moduleRecords = ref({});
const dynamicTemplates = ref({});
const moduleSelectOptions = ref({})
const doctorItems = ref([])
// Props or data coming from backend
const overallModules = ref([]) // This should be set from your actual API call


const fetchAllValues = async () => {
    try {
        const response = await axios.get(`/api/auth/SuperAdmin/dynamic/table/identities/fetch/`, {
            created_by: appConfig.USER_ID,
        });
        if (response.status === 200) {
            console.log('ress---', response);
            overallModules.value= response.data;
        }
    } catch (error) {
        console.log("Error fetching modules:", error);
    }
};
fetchAllValues()

const searchText = ref({})

// Group by module id
const groupedModules = computed(() => {
  const groups = {}
  overallModules.value.forEach(item => {
    const moduleId = item.module.id
    if (!groups[moduleId]) {
      groups[moduleId] = []
      searchText.value[moduleId] = ''
      formData.value[moduleId] = { text_output: '' }
    }
    groups[moduleId].push(item)
  })
  return groups
})

// Filter templates per module by searchText
const filteredModuleTemplates = (moduleId) => {
  return groupedModules.value[moduleId].filter(item =>
    item.value.toLowerCase().includes(searchText.value[moduleId].toLowerCase())
  )
}

// Append template value to the textarea
const appendToTextBox = (moduleId, text, moduleName) => {
  if (!formData.value[moduleId]) {
    formData.value[moduleId] = { text_output: '' }
  }

  const existing = formData.value[moduleId].text_output || ''
  const separator = existing ? '\n' : ''
  formData.value[moduleId].text_output = existing + separator + text
}

// Save logic
const saveAll = () => { 
  console.log('Saving:', formData.value)
}

const submitPrescription = () => {
  // Final submission logic here
  console.log('Prescription submitted:', {
    pet: prescriptionData.value.pet,
    doctor: prescriptionData.value.doctor,
    modules: formData.value
  })
}

const fetchAllPets = async () => {
    try {
        const response = await axios.post(`/api/auth/Customer/Pet/fetchPetsOnly/`);
        if (response.status === 200) {
            petData.value = response.data.pets;
        }
    } catch (error) {
        console.log(error);
    }
};

const fetchAllDoctors = async () => {
    try {
        const response = await fetchAllVeterinarians(appConfig.USER_ID)
        if (response.status === 200) {
            doctorItems.value = response.data.veterinarians
        }
    } catch (error) {
        console.log(error);
    }
}

const fetchAllDynamicModules = async () => {
    try {
        const response = await axios.post(`/api/auth/SuperAdmin/module/fetchAll/`, {
            created_by: appConfig.USER_ID,
        });
        if (response.status === 200) {
            moduleItems.value = response.data.results;
            DYNAMIC_COMPONENTS.value = response.data.formatted_results || {};
            const firstTab = moduleItems.value[0]?.id;
            if (firstTab) currentTab.value = firstTab;
        }
    } catch (error) {
        console.log("Error fetching modules:", error);
    }
};

const fetchFieldsByModule = async (moduleId) => {
    try {
        const response = await axios.post(`/api/auth/SuperAdmin/dynamic/property/fetchByModule/`, {
            module: moduleId,
            created_by: appConfig.USER_ID,
        });
        if (response.status === 200) {
            moduleFields.value[moduleId] = response.data.results.map((item) => ({
                ...item,
                key: item.name.toLowerCase().replace(/\s+/g, "_"),
            }));
            formData.value[moduleId] = {};
            moduleFields.value[moduleId].forEach((field) => {
                formData.value[moduleId][field.key] = "";
            });
        }
    } catch (error) {
        console.log(`Error fetching fields for module ID ${moduleId}:`, error);
    }
};

const fetchAllModuleFields = async () => {
    try {
        const moduleIds = moduleItems.value.map((item) => item.id);
        await Promise.all(moduleIds.map((id) => fetchFieldsByModule(id)));
    } catch (error) {
        console.error("Error fetching all module fields:", error);
    }
};

const fetchAllDynamicValueswithModule = async () => {
    try {
        const res = await axios.get('/api/auth/SuperAdmin/dynamic-form/fetchAll/tables/')
        if (res.status === 200) {
            transformDynamicModules(res.data.data)
            const result = res.data;
            const recordsMap = {};
            const templatesMap = {};

            Object.entries(result).forEach(([key, value]) => {
                if (key.startsWith('dynamic_')) {
                    const moduleId = value.module_id;
                    const records = value.records;

                    // Map full records
                    recordsMap[moduleId] = records;

                    // Optional: Extract default display templates
                    if (records.length && records[0].template_name) {
                        templatesMap[moduleId] = records.map(r => r.template_name);
                    }
                }
            });

            moduleRecords.value = recordsMap;
            dynamicTemplates.value = templatesMap;
        }
    } catch (error) {
        console.log(error);

    }
}

const transformDynamicModules = (data) => {
    const result = {};

    for (const [key, module] of Object.entries(data)) {
        const displayKey = module.module_name.split('_')[0]; // e.g., 'advice', 'complaints', etc.
        const options = module.records.map((rec) => {
            // Pick the first suitable field for label
            let label = Object.entries(rec).find(([k, v]) => {
                // Skip known non-label fields
                const skipKeys = ['id', 'created_at', 'updated_at', 'created_by', 'is_admin', 'is_superadmin', 'type', 'template_description'];
                return !skipKeys.includes(k) && typeof v === 'string' && v.trim();
            });
            //  console.log('label',label);

            return {
                label: label ? label[1].trim() : 'Unnamed',
                value: rec.id,
            };
        });

        result[displayKey] = options;
    }

    moduleSelectOptions.value = result;
};


onMounted(() => {
    fetchAllDynamicValueswithModule()
})

onMounted(async () => {
    await fetchAllPets();
    await fetchAllDynamicModules();
    await fetchAllModuleFields();
    await fetchAllDynamicValueswithModule();
    await fetchAllDoctors()
});

const getModuleKey = (moduleId) => {
    const dynamic_module = moduleItems.value.find((m) => m.id === moduleId);
    if (!dynamic_module || !dynamic_module.name) {
        console.warn(`Module not found or missing name for ID: ${moduleId}`);
        return null;
    }

    const key = dynamic_module.name.split('_')[0]?.toLowerCase();
    if (!moduleSelectOptions.value[key]) {
        console.warn(`No moduleSelectOptions found for key: ${key}`);
    }

    return key;
};

const filteredTemplates = (moduleId) => {
    const key = getModuleKey(moduleId);
    const templates = moduleSelectOptions.value[key] || [];

    const query = (searchText.value[moduleId] || "").toLowerCase();
    if (!query) return templates;

    return templates.filter((item) =>
        item.label.toLowerCase().includes(query)
    );
};


const generateFinalPrescription = () => {
    const combinedData = Object.values(formData.value)
        .flat() // flatten the arrays from all modules
        .filter(
            (item) =>
                item.template_name &&
                item.text_output &&
                item.text_output.trim() !== ""
        )
        .map((item) => ({
            NAME: item.template_name,
            DATA: item.text_output.split("\n").map(line => line.trim()).filter(Boolean)
        }));

    prescription.value = combinedData;
};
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
                <AppTextField label="Temperature(F)" />
              </VCol>
              <VCol cols="4">
                <AppTextField label="Weight(kg)" />
              </VCol>
              <VCol class="4">
                <AppTextField label="BP(mmHg)" />
              </VCol>
            </VRow>
          </VCard>

          <!-- Grouped by unique module id -->
          <VCol v-for="(items, moduleId) in groupedModules" :key="moduleId">
            <VCard class="mb-6">
              <VCardText>
                <VRow class="12">
                  <!-- LEFT COLUMN: Templates List -->
                  <VCol cols="3">
                    <span>Select {{ items[0].module.name }}</span>
                    <div class="template-list-box">
                      <VTextField v-model="searchText[moduleId]" label="Search templates"
                        prepend-inner-icon="mdi-magnify" dense hide-details />
                      <VList density="compact" nav>
                        <VListItem v-for="item in filteredModuleTemplates(moduleId)" :key="item.value"
                          @click="appendToTextBox(moduleId, item.value, item.module.name)" class="template-item">
                          <VListItemTitle>{{ item.value }}</VListItemTitle>
                          <VDivider class="mt-3" />
                        </VListItem>
                      </VList>
                    </div>
                  </VCol>

                  <!-- RIGHT COLUMN: Text Output -->
                  <VCol cols="9">
                    <AppTextarea v-model="formData[moduleId].text_output"
                      :label="'Write ' + items[0].module.name" rows="8" outlined />
                  </VCol>
                </VRow>
              </VCardText>
            </VCard>
          </VCol>

          <VCol cols="12" class="text-center mt-4">
            <VBtn type="submit" @click="saveAll" color="primary">Save All</VBtn>
          </VCol>
        </VForm>
      </VCard>
    </div>
  </section>
</template>


<style scoped>
.template-list-box {
    max-height: 250px;
    overflow-y: auto;
    border: 1px solid #ddd;
    border-radius: 8px;
    padding: 4px;
}

.template-item {
    cursor: pointer;
    transition: background-color 0.2s ease;
}

.template-item:hover {
    background-color: #f5f5f5;
}

.template-list-box {
    max-height: 250px;
    overflow-y: auto;
    border: 1px solid #ddd;
    border-radius: 8px;
    padding: 4px;
}

.template-item {
    cursor: pointer;
    transition: background-color 0.2s ease;
}

.template-item:hover {
    background-color: #f5f5f5;
}
</style>
