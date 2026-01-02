<script setup>
import axios from '@axios'
import AppSearchHeaderBg from '@images/pages/app-search-header-bg.png'

import {
  requiredValidator,
} from '@validators'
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
  isDialogOpen: {
    type: Boolean,
    required: true,
  },
  propertyData: {
    required: true,
    type: []
  }
})

const emit = defineEmits([
  'update:isDialogOpen',
  'propertyData',
])


const route = useRoute()
const isFormValid = ref(false)
const refForm = ref()
const name = ref(props.propertyData ? props.propertyData.name : '')
const unit = ref(props.propertyData ? props.propertyData.unit : '')
const input_type = ref(props.propertyData ? props.propertyData.input_type : '')

const userData = ref('')
const snacMsg = ref('')
const isSnackbarVisible = ref(false)
const snackbarColor = ref('success')
const isUpdate = ref(false)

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

]);


const checkEdit = () => {
  if (props.propertyData != null) {
    isUpdate.value = true;
  }
}

checkEdit();

userData.value = JSON.parse(localStorage.getItem('userData'))

// 👉 drawer close
const closeNavigationDrawer = () => {
  emit('update:isDialogOpen', false)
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


const onSubmit = () => {
  refForm.value?.validate().then(async ({ valid }) => {
    if (valid) {
      emit('propertyData', {
        name: name.value,
        unit: unit.value,
        input_type: input_type.value,
      })

      try {
        if (!isUpdate.value) {
          const response = await axios.post(`/api/auth/SuperAdmin/vitals/property/create/`, {
            name: name.value,
            unit: unit.value,
            input_type: input_type.value,
          }, 
        // {
        //   headers: {
        //     Authorization: `Bearer ${accessToken}`,
        //     "Content-Type": "application/json"
        //   }
        // }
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
    const response = await axios.post(`/api/auth/SuperAdmin/vitals/property/update/?vitalPropertyId=${props.propertyData.id}`, {
      name: name.value,
      unit: unit.value,
      input_type: input_type.value,
    }, 
  // {
  //   headers: {
  //     Authorization: `Bearer ${accessToken}`,
  //     "Content-Type": "application/json"
  //   }
  // }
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
  emit('update:isDialogOpen', val)
}
</script>

<template>
  <section>
    <VDialog persistent v-model="props.isDialogOpen" max-width="600"
      @update:model-value="(val) => $emit('update:isDialogOpen', val)">
      <DialogCloseBtn @click="closeNavigationDrawer" />
      <PerfectScrollbar :options="{ wheelPropagation: false }">
        <VCard title="Add New Vital Property" flat class="search-header">
          <VCardText :style="`background: url(${AppSearchHeaderBg});`">
            <!-- 👉 Form -->
            <VForm ref="refForm" v-model="isFormValid" @submit.prevent="onSubmit">
              <VRow>
                <!-- 👉 Property Name -->
                <VCol cols="12">
                  <AppTextField v-model="name" :rules="[requiredValidator]" label="Property Name" />
                </VCol>

                <!-- 👉 Property Unit -->
                <VCol cols="12">
                  <AppSelect v-model="unit" :items="unitItems" item-title="title" item-value="value"
                    :rules="[requiredValidator]" label="Property Unit" />
                </VCol>

                <VCol cols="12">
                  <AppSelect v-model="input_type" label="Select Input Type" :rules="[requiredValidator]"
                    :items="[{ title: 'Select Input-type', value: null, disabled: true }, { title: 'Number', value: 'number' }, { title: 'Text', value: 'text' },]" />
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
      </PerfectScrollbar>
    </VDialog>
  </section>

</template>

<style scoped>
.search-header {
  padding: 2rem !important;
  background-size: cover !important;
}

.search-header-input {
  border-radius: 0.25rem !important;
  border-radius: 0.375rem !important;
  background-color: rgb(var(--v-theme-surface));
  max-inline-size: 40.125rem !important;

  .v-field__prepend-inner {
    i {
      inset-block-start: 3px !important;

    }
  }
}

@media (max-width: 37.5rem) {
  .search-header {
    padding: 1.5rem !important;
  }
}
</style>
