<script setup>
import axios from '@axios'
import avatar1 from '@images/avatars/avatar-14.png'
import AppSearchHeaderBg from '@images/pages/app-search-header-bg.png'

import {
  emailValidator,
  requiredValidator,
} from '@validators'
import { watch } from 'vue'
import { useRoute } from 'vue-router'
import { PerfectScrollbar } from 'vue3-perfect-scrollbar'
import appConfig from '@/services/appConfig'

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
  moduleData: {
    required: true,
    type: []
  }
})

const emit = defineEmits([
  'update:isDialogOpen',
  'moduleData',
])

const route = useRoute()
const isFormValid = ref(false)
const refForm = ref()
const name = ref(props.moduleData ? props.moduleData.name : '')
const description = ref(props.moduleData ? props.moduleData.description : '')
const moduleValue = ref(props.moduleData ? props.moduleData.value : '')

const userData = ref('')
const snacMsg = ref('')
const isSnackbarVisible = ref(false)
const snackbarColor = ref('success')
const isUpdate = ref(false)


const checkEdit = () => {
  if (props.moduleData != null) {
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

let accessToken;
  // Get token from storage
if (appConfig.user_role != "superAdmin") {
  const rawToken = localStorage.getItem("accessToken");
  if (!rawToken) {
    throw new Error("No access token found");
  }

  // Parse token (handle cases where it's stored as JSON string)
  try {
    accessToken = JSON.parse(rawToken);
  } catch (e) {
    accessToken = rawToken; // If it's not JSON, use directly
  }
}

const onSubmit = () => {
  refForm.value?.validate().then(async ({ valid }) => {
    if (valid) {
      emit('moduleData', {
        created_by: appConfig.USER_ID,
        name: name.value,
        value: moduleValue.value,
        description: description.value,
      })

      try {
        if (!isUpdate.value) {
          const response = await axios.post(`/api/auth/SuperAdmin/module/create/`, {
            name: name.value,
            created_by: appConfig.USER_ID,
            value: moduleValue.value,
            description: description.value,
          },
            {
              headers: {
                'Authorization': `Bearer ${accessToken}`,
                'Content-Type': 'application/json'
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
    const response = await axios.post(`/api/auth/SuperAdmin/module/update/?module=${props.moduleData.id}`, {
      name: name.value,
      created_by: appConfig.USER_ID,
      value: moduleValue.value,
      description: description.value,
    },
      {
        headers: {
          'Authorization': `Bearer ${accessToken}`,
          'Content-Type': 'application/json'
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
  emit('update:isDialogOpen', val)
}
</script>

<template>
  <section>
    <VDialog persistent v-model="props.isDialogOpen" max-width="600"
      @update:model-value="(val) => $emit('update:isDialogOpen', val)">
      <DialogCloseBtn @click="closeNavigationDrawer" />
      <PerfectScrollbar :options="{ wheelPropagation: false }">
        <VCard title="Add New Module" flat class="search-header">
          <VCardText :style="`background: url(${AppSearchHeaderBg});`">
            <!-- 👉 Form -->
            <VForm ref="refForm" v-model="isFormValid" @submit.prevent="onSubmit">
              <VRow>
                <!-- 👉 Property Name -->
                <VCol cols="12">
                  <AppTextField v-model="name" :rules="[requiredValidator]" label="Title" />
                </VCol>

                <VCol cols="12">
                  <AppTextField v-model="moduleValue" label="Value" />
                </VCol>

                <!-- 👉 Property Name -->
                <VCol cols="12">
                  <AppTextarea v-model="description" label="Description" />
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
