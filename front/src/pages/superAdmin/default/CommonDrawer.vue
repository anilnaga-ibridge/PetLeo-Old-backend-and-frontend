<script setup>
import { fetchAllServiceProviders } from '@/apiServices/serviceProviers'
import appConfig from '@/services/appConfig'
import axios from '@axios'
import avatar1 from '@images/avatars/avatar-14.png'
import { emailValidator, requiredValidator } from '@validators'
import { ref, reactive, watch, nextTick } from 'vue'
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
  userData: {
    required: true,
    type: String
  },
  moduleData: {
    required: true,
    type: Object
  },
  editData: {
    required: false,
    type: Object
  },
})

// Reactive form data
const formData = reactive({})

// Initialize form data based on `moduleData.properties` and prefill if `editData` exists
const createModel = () => {
  props.moduleData.properties.forEach(prop => {
    formData[prop.key] = props.editData ? props.editData[prop.key] || '' : ''
  })
}

// Watch for changes in `editData` and reinitialize form
watch(() => props.editData, createModel, { immediate: true })

const emit = defineEmits([
  'update:isDrawerOpen',
  'userData',
  'moduleData',
  'dynamicValuesData',
])

const route = useRoute()
const isFormValid = ref(false)
const refForm = ref()

const snacMsg = ref('')
const isSnackbarVisible = ref(false)
const snackbarColor = ref('success')
const isUpdate = ref(false)

// Check if editing
const checkEdit = () => {
  isUpdate.value = !!props.editData
}

checkEdit()

// 👉 Close drawer
const closeNavigationDrawer = () => {
  emit('update:isDrawerOpen', false)
  nextTick(() => {
    refForm.value?.reset()
    refForm.value?.resetValidation()
  })
}

const handleResponseError = (error) => {
  console.error(error)
  snacMsg.value = error.response?.data?.error || 'An error occurred'
  isSnackbarVisible.value = true
  snackbarColor.value = 'error'
}

const handleResponseSuccess = (response) => {
  snacMsg.value = response.data?.message || 'Operation completed successfully.'
  isSnackbarVisible.value = true
  snackbarColor.value = 'success'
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

const onSubmit = async () => {
  refForm.value?.validate().then(async ({ valid }) => {
    if (valid) {
      const updatedForm = {
        data: formData,
        module_id: props.moduleData.id,
        module_name: props.moduleData.name,
        created_by: appConfig.USER_ID
      }

      try {
        if (!isUpdate.value) {
          const res = await axios.post(`/api/auth/SuperAdmin/dynamic-form/create/`, updatedForm,
            {
              headers: {
                Authorization: `Bearer ${accessToken}`,
                "Content-Type": "application/json"
              }
            }
          )
          if (res.status === 201) {
            handleResponseSuccess(res)
            closeNavigationDrawer()
          }
        } else {
          await updateData()
        }
      } catch (error) {
        handleResponseError(error)
      }
    }
  })
}

const updateData = async () => {
  try {
    const updatedForm = {
      data: formData, // Use formData instead of props.editData
      id: props.editData.id,
      module_id: props.moduleData.id,
      module_name: props.moduleData.name,

    }
    const res = await axios.post(`/api/auth/SuperAdmin/dynamic-form/update/`, updatedForm,
      {
        headers: {
          Authorization: `Bearer ${accessToken}`,
          "Content-Type": "application/json"
        }
      }
    )
    if (res.status === 200) {
      closeNavigationDrawer()
      handleResponseSuccess(res)
    }
  } catch (error) {
    handleResponseError(error)
  }
}

</script>

<template>
  <section>
    <VDialog v-model="props.isDrawerOpen" max-width="600">
      <DialogCloseBtn @click="$emit('update:isDrawerOpen', false)" />
      <PerfectScrollbar :options="{ wheelPropagation: false }">
        <VCard flat>
          <VCardText>
            <VForm ref="refForm" v-model="isFormValid" @submit.prevent="onSubmit">
              <VRow>
                <!-- Dynamically Generated Fields -->
                <VCol cols="12" v-for="property in props.moduleData.properties" :key="property.id">
                  <AppTextField v-model="formData[property.key]" :label="property.name" />
                </VCol>

                <!-- Submit and Cancel -->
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
