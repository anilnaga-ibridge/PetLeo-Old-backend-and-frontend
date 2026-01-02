<script setup>
import { requiredValidator } from '@/@core/utils/validators';
import { fetchAllServicesWithChidren } from '@/apiServices/StaticServices/api';
import axios from '@axios';
import { computed, ref, watch } from 'vue';
import { VForm } from 'vuetify/components/VForm';

const props = defineProps({
  rolePermissions: {
    type: Object,
    required: false,
    default: () => ({
      name: '',
      permissions: [],
    }),
  },
  isDialogVisible: {
    type: Boolean,
    required: true,
  },
  updateData: {
    type: Object,
    required: false,
  },
  rolesData: {
    type: Object,
    required: false,
  }
});


const role_name = ref(props.updateData ? props.updateData.role_name : props.rolesData ? props.rolesData : null);
const isSnackbarVisible = ref(false);
const snackbarColor = ref('success');
const snacMsg = ref('');
const isFormValid = ref(false);
const refForm = ref();
const isUpdate = ref(false);

const isSelectAll = ref(false);
const role = ref('');
const refPermissionForm = ref();

const roleIdForUpdate = ref();

const servicesAndPermissions = ref(props.updateData ? props.updateData.services : []);

const updateData = () => {
  if (props.updateData != null) {
    isUpdate.value = true;
    roleIdForUpdate.value = props.updateData.role_id;
    servicesAndPermissions.value = props.updateData.services;
  }
}
updateData()

const emit = defineEmits([
  'update:isDialogVisible',
  'update:rolePermissions',
]);


const handleResponseError = (error) => {
  console.error(error);
  const status = error.response?.data?.status;
  snacMsg.value = error.response?.data?.error || 'An error occurred';
  isSnackbarVisible.value = true;
  snackbarColor.value = 'error';
};

const handleResponseSuccess = (response) => {
  const successMessage = response.data?.message || 'Operation completed successfully.';
  snacMsg.value = successMessage;
  isSnackbarVisible.value = true;
  snackbarColor.value = 'success';
};

const fetchAllServicesWithChidrenApi = async () => {
  if (props.updateData == null)
    try {
      const response = await fetchAllServicesWithChidren();
      if (response.status === 200) {
        servicesAndPermissions.value = response.data.services;
      }
    } catch (error) {
      console.error(error);
    }
};

fetchAllServicesWithChidrenApi();

const checkedCount = computed(() => {
  let counter = 0;
  if (servicesAndPermissions.value.length >= 0) {
    servicesAndPermissions.value.forEach((service) => {
      service.permissions.forEach((permission) => {
        Object.entries(permission).forEach(([key, value]) => {
          if (key !== 'name' && value) counter++;
        });
      });
    });
    return counter;
  }

});

const isIndeterminate = computed(() => {
  if (servicesAndPermissions.value.length >= 0) {
    const totalPermissions = servicesAndPermissions.value.reduce((total, service) => {
      return (
        total +
        service.permissions.reduce(
          (sum, permission) => sum + Object.keys(permission).length - 1,
          0
        )
      );
    }, 0);
    return checkedCount.value > 0 && checkedCount.value < totalPermissions;
  }
});

// Watch for changes in servicesAndPermissions
watch(
  servicesAndPermissions,
  { deep: true }
);

// Watch select all toggle
watch(isSelectAll, (val) => {
  servicesAndPermissions.value.forEach((service) => {
    service.permissions.forEach((permission) => {
      Object.keys(permission).forEach((key) => {
        if (key !== 'name') permission[key] = val;
      });
    });
  });
});

// Watch indeterminate status
watch(isIndeterminate, () => {
  if (!isIndeterminate.value) isSelectAll.value = false;
});



// Submit role permissions
const onSubmit = async () => {
  refForm.value?.validate().then(async ({ valid }) => {
    if (valid) {
      emit('rolesData', {
        role_name: role_name.value,
        services: servicesAndPermissions.value,
      });
      if (!isUpdate.value) {
        await axios.post('/api/auth/RolesAndPermissions/add/', {
          role_name: role_name.value,
          services: servicesAndPermissions.value,
        }, 
      // {
      //   headers: {
      //     // Authorization: `Bearer ${accessToken}`,
      //     "Content-Type": "application/json"
      //   }
      // }
      ).then((response) => {
          if (response.status === 201) {
            isUpdate.value = false;
            onReset()

            handleResponseSuccess(response);
          }
        }).catch((e) => {
          console.error(e);
          handleResponseError(e);
        });
      } else {
        await onUpdateRole()
      }
    }
  });
};

const onUpdateRole = async () => {
  try {
    const response = await axios.post(`/api/auth/RolesAndPermissions/update/?role_id=${roleIdForUpdate.value}`, {

      role_name: role_name.value,
      services: servicesAndPermissions.value,
    },
  // {
  //   headers: {
  //     // Authorization: `Bearer ${accessToken}`,
  //     "Content-Type": "application/json"
  //   }
  // }
  );
    if (response.status === 200) {
      handleResponseSuccess(response);
      onReset()
    }
  } catch (error) {
    handleResponseError(error);
  }
};

const handleDrawerModelValueUpdate = (val) => {
  emit('update:isDrawerOpen', val);
};

const onReset = () => {
  emit('update:isDialogVisible', false);
  isSelectAll.value = false;
  refPermissionForm.value?.reset();
};
const toggleSelectAll = (permission) => {
  if (permission.select) {
    // If "Select All" is checked, set all checkboxes to true
    permission.viewOnly = true;
    permission.viewGlobally = true;
    permission.create = true;
    permission.edit = true;
    permission.delete = true;
  } else {
    // If "Select All" is unchecked, reset all checkboxes to false
    permission.viewOnly = false;
    permission.viewGlobally = false;
    permission.create = false;
    permission.edit = false;
    permission.delete = false;
  }
};
</script>


<template>
  <section>
    <VDialog :width="$vuetify.display.smAndDown ? 'auto' :  900" :model-value="props.isDialogVisible"
      @update:model-value="onReset" persistent>
      <VCard class="pa-sm-8 pa-5">
        <VCardTitle class="text-h3 mb-3">
          {{ props.rolePermissions.name ? 'Edit' : 'Add New' }} Permissions
        </VCardTitle>
        <VForm ref="refForm" v-model="isFormValid" @submit.prevent="onSubmit">
          <AppTextField v-model="role_name" label="Role Name" placeholder="Enter Role Name"
          :rules="[requiredValidator]" />
          <div v-for="(data, index) in servicesAndPermissions" :key="index">
            <h6 class="text-h4 mt-8 mb-3">{{ data.service }}</h6>

            <VTable class="permission-table text-no-wrap">
              <template v-for="(permission, key) in data.permissions" :key="permission.name">
                <tr>
                  <td>{{ permission.name }}</td>
                  <td>
                    <VCheckbox v-model="permission.viewOnly" label="View Only" />
                  </td>
                  <td>
                    <VCheckbox v-model="permission.viewGlobally" label="View Globally" />
                  </td>
                  <td>
                    <VCheckbox v-model="permission.create" label="Create" />
                  </td>
                  <td>
                    <VCheckbox v-model="permission.edit" label="Edit" />
                  </td>
                  <td>
                    <VCheckbox v-model="permission.delete" label="Delete" />
                  </td>
                  <td>
                    <VCheckbox v-model="permission.select" label="Select All" @change="toggleSelectAll(permission)" />
                  </td>
                </tr>
              </template>
            </VTable>
          </div>

          <div class="d-flex align-center justify-center gap-3 mt-6">
            <VBtn @click="onSubmit">Save</VBtn>
            <VBtn color="secondary" variant="tonal" @click="onReset">Close</VBtn>
          </div>
        </VForm>
      </VCard>
    </VDialog>
    <VSnackbar v-model="isSnackbarVisible" timeout="1000" :color="snackbarColor" location="bottom start"
      transition="scroll-y-reverse-transition">
      <div class="text-center">
        {{ snacMsg }}
      </div>
      <template #actions>
        <VBtn style="background-color: aliceblue !important;" color="primary" @click="isSnackbarVisible = false">
          Close
        </VBtn>
      </template>
    </VSnackbar>
  </section>
</template>



<style lang="scss">
.permission-table {
  td {
    border-block-end: 1px solid rgba(var(--v-border-color), var(--v-border-opacity));
    padding-block: 0.5rem;

    .v-checkbox {
      min-inline-size: 4.75rem;
    }

    &:not(:first-child) {
      padding-inline: 0.5rem;
    }

    .v-label {
      white-space: nowrap;
    }
  }
}
</style>

