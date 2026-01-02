<script setup>
import axios from '@axios'
import {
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
  ServiceEditData: {
    required: true,
    type: []
  },

})

const emit = defineEmits([
  'update:isDrawerOpen',
  'ServiceEditData',
])


const route = useRoute()
const isFormValid = ref(false)
const refForm = ref()
const name = ref(props.ServiceEditData ? props.ServiceEditData.name : '')
const display = ref(props.ServiceEditData ? props.ServiceEditData.display : '')


const userData = ref('')
const snacMsg = ref('')
const isSnackbarVisible = ref(false)
const snackbarColor = ref('success')
const isUpdate = ref(false)
const is_superadmin_registration = ref(true)


const checkEdit = () => {
  if (props.ServiceEditData != null) {
    isUpdate.value = true;
  } else {
    isUpdate.value = false;

  }

}

checkEdit();

userData.value = JSON.parse(localStorage.getItem('userData'))

// 👉 drawer close
const closeNavigationDrawer = () => {
  emit('update:isDrawerOpen', false)
  isUpdate.value = false;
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
      emit('ServiceEditData', {
        name: name.value,
        display: display.value,
      })

      try {
        if (!isUpdate.value) {
          const response = await axios.post(`/api/auth/dynamic/services/create/`, {
            name: name.value,
            display: display.value,

          });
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
    const response = await axios.post(`/api/auth/dynamic/services/update/?id=${props.ServiceEditData.id}`, {
      name: name.value,
      display: display.value,

    })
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
    <VNavigationDrawer persistent :width="400" location="end" class="scrollable-content"
      :model-value="props.isDrawerOpen" @update:model-value="handleDrawerModelValueUpdate">
      <!-- 👉 Title -->
      <AppDrawe-rHeaderSection title="Add User" @cancel="closeNavigationDrawer" />

      <PerfectScrollbar :options="{ wheelPropagation: false }">
        <VCard flat title="Add New Service">
          <VCardText>

            <!-- 👉 Form -->
            <VForm ref="refForm" v-model="isFormValid" @submit.prevent="onSubmit">
              <VRow>
                <!-- 👉 Property name -->
                <VCol cols="12">
                  <AppTextField v-model="display" :rules="[requiredValidator]" label="Service Name" />
                </VCol>

                <VCol cols="12">
                  <AppTextField v-model="name" :rules="[requiredValidator]" label="Service Value" />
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
    </VNavigationDrawer>
  </section>

</template>
