<!-- <script setup>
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
const sendVia = ref({ email: false, sms: false, whatsapp: false });
const moduleRecords = ref({});
const dynamicTemplates = ref({});

const dynamicValueItems = ref([])

const moduleSelectOptions = ref({})
const selectedValues = ref({})
const doctorItems = ref([])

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
        const res = await axios.get('/api/auth/SuperAdmin/default/params/value/prescriptionData/')
        console.log('resresres',res);
        
        if (res.status === 200) {
            // transformDynamicModules(res.data.data)
            // const result = res.data;
            // const recordsMap = {};
            // const templatesMap = {};

            // Object.entries(result).forEach(([key, value]) => {
            //     if (key.startsWith('dynamic_')) {
            //         const moduleId = value.module_id;
            //         const records = value.records;

            //         // Map full records
            //         recordsMap[moduleId] = records;

            //         // Optional: Extract default display templates
            //         if (records.length && records[0].template_name) {
            //             templatesMap[moduleId] = records.map(r => r.template_name);
            //         }
            //     }
            // });

            // moduleRecords.value = recordsMap;
            // dynamicTemplates.value = templatesMap;
        }
    } catch (error) {
        console.log(error);

    }
}


const transformDynamicModules = (data) => {
  const result = {};

  for (const [key, module] of Object.entries(data)) {
    const displayKey = module.module_name.split('_')[0]; 
    const options = module.records.map((rec) => {
      let label = Object.entries(rec).find(([k, v]) => {
        const skipKeys = ['id', 'created_at', 'updated_at', 'created_by', 'is_admin', 'is_superadmin', 'type', 'template_description'];
        return !skipKeys.includes(k) && typeof v === 'string' && v.trim();
      });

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

const appendToTextBox = (moduleId, text, name) => {
    const currentText = formData.value[moduleId]?.text_output || "";
    const newText = currentText.trim() ? `${currentText}\n${text}` : text;
    formData.value[moduleId].text_output = newText;
    formData.value[moduleId].template_name = name

};

const searchText = ref({});

const filteredTemplates = (moduleId) => {
    const key = getModuleKey(moduleId);
    const templates = moduleSelectOptions.value[key] || [];

    const query = (searchText.value[moduleId] || "").toLowerCase();
    if (!query) return templates;

    return templates.filter((item) =>
        item.label.toLowerCase().includes(query)
    );
};

const saveAll = async () => {
    generateFinalPrescription()
}
const prescription = ref();
const generateFinalPrescription = () => {
    const combinedData = Object.values(formData.value)
        .flat() 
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
const submitPrescription = async () => {
  try {
    generateFinalPrescription(); 

    const getDynamicText = (nameKey) => {
      const module = Object.values(formData.value).find(
        item => item.template_name?.toLowerCase()?.includes(nameKey.toLowerCase())
      );
      return module?.text_output || "";
    };

    const payload = {
      admin: appConfig.USER_ID,
      patient: prescriptionData.value.pet,
      attending_doctor: prescriptionData.value.doctor,
      owner: petData.value.find(pet => pet.id === prescriptionData.value.pet)?.owner || null,
      temperature: prescriptionData.value.temp,
      weight: prescriptionData.value.weight,
      blood_pressure: prescriptionData.value.bp,
      advice: getDynamicText("advice"),
      complaint: getDynamicText("complaint"),
      diagnosis: getDynamicText("diagnosis"),
      path_labs: getDynamicText("path"),
      history_and_examination: getDynamicText("history"),
      suggested_pharmacy: getDynamicText("pharmacy"),
      consultancy_type: "in_clinic", 
      medicine_prescriptions: [],
    };

    const medicineModule = Object.values(formData.value).find(
      item => item.template_name?.toLowerCase()?.includes("medicine")
    );
    if (medicineModule) {
      const medicineLines = medicineModule.text_output
        .split("\n")
        .map(line => line.trim())
        .filter(Boolean);

      payload.medicine_prescriptions = medicineLines.map(line => {
        const [name, company, strength, dosage, instructions] = line.split("|").map(x => x.trim());
        return {
          medicine: {
            name: name || "",
            company: company || "",
            strength: strength || "",
          },
          dosage: dosage || "",
          instructions: instructions || "",
        };
      });
    }


    const res = await axios.post(`/api/auth/prescription/create/`, payload);
  } catch (error) {
    console.error("Failed to submit prescription:", error);
  }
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
                                        item-title="fullName" item-value="id" label="Select Patient (Pet)" />
                                </VCol>
                            </VRow>
                        </VCardText>
                    </VCol>
                </VRow>

                <VDivider />
                <VForm ref="refVForm" @submit.prevent="submitPrescription">
                    <VCol v-for="(fields, moduleId) in moduleFields" :key="moduleId">
                        <VCard class="mb-6">
                            <VCardText>
                               

                                <VRow class="12">
                                    <VCol cols="3">
                                        <span>Select {{moduleItems.find((m) => m.id === moduleId)?.name || "Module"
                                        }}</span>
                                        <div class="template-list-box">
                                            <VTextField v-model="searchText[moduleId]" label="Search templates"
                                                prepend-inner-icon="mdi-magnify" dense hide-details />
                                            <VList density="compact" nav>
                                                <VListItem
                                                    v-for="item in moduleSelectOptions[getModuleKey(moduleId)] || []"
                                                    :key="item.value"
                                                    @click="appendToTextBox(moduleId, item.label, moduleItems.find((m) => m.id === moduleId)?.name)"
                                                    class="template-item">

                                                    <VListItemTitle>{{ item.label }}</VListItemTitle>
                                                    <VDivider class="mt-3" />
                                                </VListItem>

                                            </VList>
                                        </div>
                                    </VCol>

                                    <VCol cols="9">
                                        <AppTextarea v-model="formData[moduleId].text_output"
                                            :label="'Write ' + moduleItems.find((m) => m.id === moduleId)?.name || 'Module'"
                                            rows="8" outlined />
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
</style> -->


<template>
  <section>
    <div>
      <VCard>
        <VRow class="12">
          <VCol class="6">
            <VCardText>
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
              </VRow>
            </VCardText>
          </VCol>
          <VCol class="6">
            <VCardText>
              <VRow>
                <VCol cols="12">
                  <AppSelect 
                    v-model="prescriptionData.doctor" 
                    :items="doctorItems"
                    item-title="fullName" 
                    item-value="id" 
                    label="Select Doctor" 
                  />
                </VCol>
              </VRow>
            </VCardText>
          </VCol>
        </VRow>

        <VDivider />
       <VForm ref="refVForm" @submit.prevent="submitPrescription">
  <VCol v-for="(module, moduleName) in modules" :key="module.module_id">
    <VCard class="mb-6" v-if="module.fields && module.fields.length">
      <VCardText>
        <VRow class="12">
          <VCol cols="3">
            <!-- Search Input -->
            <span>Select {{ moduleName }}</span>
            <div class="template-list-box">
              <VTextField 
                v-model="searchText[module.module_id]" 
                label="Search templates"
                prepend-inner-icon="mdi-magnify" 
                dense 
                hide-details 
              />
              <VList density="compact" nav>
                <template v-for="(field, index) in module.fields" :key="field.property_id">
                  <VListItem
                    v-if="field.value !== null && field.value !== ''"
                    @click="appendToTextBox(module.module_id, field.value, moduleName)"
                    class="template-item"
                  >
                    <VListItemTitle>{{ field.value }}</VListItemTitle>
                    <VDivider class="mt-3" v-if="index < module.fields.length - 1" />
                  </VListItem>
                </template>
              </VList>
            </div>
          </VCol>

          <!-- RIGHT COLUMN: Editable text box -->
          <VCol cols="9">
            <AppTextarea 
              v-model="formData[module.module_id].text_output"
              :label="'Write ' + moduleName"
              rows="8" 
              outlined 
            />
          </VCol>
        </VRow>
      </VCardText>
    </VCard>
  </VCol>

  <VCol cols="12" class="text-center mt-4">
    <VBtn 
      type="submit" 
      @click="saveAll" 
      color="primary"
      :disabled="!hasValidFields"
    >
      Save All
    </VBtn>
  </VCol>
</VForm>
      </VCard>
    </div>
  </section>
</template>

<script setup>
import { ref, onMounted } from 'vue';
import axios from 'axios';

// Reactive state
const modules = ref({});
const prescriptionData = ref({
  pet: null,
  doctor: null
});
const petData = ref([]);
const doctorItems = ref([]);
const searchText = ref({});
const formData = ref({});

// Methods
const fetchModules = async () => {
  try {
    const response = await axios.get('/api/auth/SuperAdmin/default/params/value/prescriptionData/');
    modules.value = response.data.modules;
    console.log('response.data.modules;',response.data);
    
    console.log('modules.value ',modules.value );
    
    // Initialize formData and searchText for each module
    Object.keys(modules.value).forEach(moduleName => {
      const module = modules.value[moduleName];
      formData.value[module.module_id] = {
        text_output: ''
      };
      searchText.value[module.module_id] = '';
    });
  } catch (error) {
    console.error('Error fetching modules:', error);
  }
};

const appendToTextBox = (moduleId, text, moduleName) => {
  if (!formData.value[moduleId]) {
    formData.value[moduleId] = { text_output: '' };
  }
  
  // Append the selected text to the textarea
  const currentText = formData.value[moduleId].text_output;
  formData.value[moduleId].text_output = currentText 
    ? `${currentText}\n${text}` 
    : text;
};

const saveAll = () => {
  // Handle saving all form data
  console.log('Form data to save:', formData.value);
  // Add your save logic here
};

const submitPrescription = () => {
  // Handle form submission
  console.log('Prescription submitted:', prescriptionData.value);
  // Add your submission logic here
};

// Lifecycle hook
onMounted(() => {
  fetchModules();
});
</script>

<style scoped>
.template-list-box {
  border: 1px solid #e0e0e0;
  border-radius: 4px;
  padding: 8px;
  max-height: 300px;
  overflow-y: auto;
}

.template-item {
  cursor: pointer;
  padding: 8px;
}

.template-item:hover {
  background-color: #f5f5f5;
}
</style>