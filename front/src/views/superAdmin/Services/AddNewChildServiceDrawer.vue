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
  childServicesData: {
    required: true,
    type: []
  },

})


const emit = defineEmits([
  'update:isDrawerOpen',
  'childServicesData',
])


const route = useRoute()
const isFormValid = ref(false)
const refForm = ref()
const name = ref(props.childServicesData ? props.childServicesData.name : '')
const value = ref(props.childServicesData ? props.childServicesData.value : '')
const parentService = ref(props.childServicesData ? props.childServicesData.service : '')
const permissions = ref([
  { title: "Create", value: "can_create" },
  { title: "Edit", value: "can_edit" },
  { title: "Delete", value: "can_delete" },
  { title: "View Only", value: "viewOnly" },
  { title: "View Globally", value: "viewGlobally" },
]);

const selectedPermissions = ref({
  can_create: props.childServicesData ? props.childServicesData.can_create : false,
  can_edit: props.childServicesData ? props.childServicesData.can_edit : false,
  can_delete: props.childServicesData ? props.childServicesData.can_delete : false,
  viewOnly: props.childServicesData ? props.childServicesData.viewOnly : false,
  viewGlobally: props.childServicesData ? props.childServicesData.viewGlobally : false,
});
watch(selectedPermissions, (newValue, oldValue) => {
})

// Toggle permission values on change
const updatePermissions = (permission) => {
  selectedPermissions.value[permission] = !selectedPermissions.value[permission];
};


const userData = ref('')
const snacMsg = ref('')
const isSnackbarVisible = ref(false)
const snackbarColor = ref('success')
const isUpdate = ref(false)
const parentServiceItem = ref()


const checkEdit = () => {
  if (props.childServicesData != null) {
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

const fetchAllServiceForDropdown = async () => {
  try {
    const response = await axios.post(`/api/auth/dynamic/services/fetchAll/`)
    if (response.status === 200) {
      parentServiceItem.value = response.data.results
    }
  } catch (error) {

  }

}
watch(fetchAllServiceForDropdown)

const onSubmit = () => {
  const payload = {
    name: name.value,
    value: value.value,
    service: parentService.value,
    ...selectedPermissions.value, // Include selected permissions
  };
  refForm.value?.validate().then(async ({ valid }) => {
    if (valid) {
      emit('childServicesData', {
        payload
      })

      try {
        if (!isUpdate.value) {
          const response = await axios.post(`/api/auth/dynamic/services/child/create/`, payload, {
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
  const payload = {
    name: name.value,
    value: value.value,
    service: parentService.value,
    ...selectedPermissions.value, // Include selected permissions
  };
  try {
    const response = await axios.post(`/api/auth/dynamic/services/child/update/?id=${props.childServicesData.id}`, payload)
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
                <VCol cols="12">
                  <AppSelect v-model="parentService" :items="parentServiceItem" item-title="display" item-value="id"
                    :rules="[requiredValidator]" label="Chile Service Name" />
                </VCol>
                <!-- 👉 Property name -->
                <VCol cols="12">
                  <AppTextField v-model="name" :rules="[requiredValidator]" label="Chile Service Name" />
                </VCol>
                <VCol cols="12">
                  <AppTextField v-model="value" :rules="[requiredValidator]" label="Chile Service value" />
                </VCol>

                <VCol cols="12">
                  <VCheckbox v-for="item in permissions" :key="item" :model-value="selectedPermissions[item.value]"
                    :label="item.title" @update:model-value="(val) => updatePermissions(item.value, val)" />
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
