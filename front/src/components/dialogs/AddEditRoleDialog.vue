<script setup>
import { AddNewRole, fetchAllServicesWithChidren } from '@/apiServices/StaticServices/api';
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
});

const emit = defineEmits([
  'update:isDialogVisible',
  'update:rolePermissions',
]);

const servicesAndPermissions = ref([
  // {
  //   service: "Boarding",
  //   permissions: {
  //     boardingBookings: {
  //       name: 'Boarding Bookings',
  //       value: 'boardingBookings',
  //       viewOnly: false,
  //       viewGlobally: false,
  //       create: false,
  //       edit: false,
  //       delete: false,
  //     },
  //     boardersList: {
  //       name: 'Boarders',
  //       value: 'boarderList',
  //       viewOnly: false,
  //       viewGlobally: false,
  //       add: false,
  //       edit: false,
  //       delete: false,
  //     },
  //     sericeFacility: {
  //       name: 'Service Facility',
  //       value: 'boardingFacilityList',
  //       viewOnly: false,
  //       viewGlobally: false,
  //       add: false,
  //       edit: false,
  //       delete: false,
  //     },
  //   },
  // },
  // {
  //   service: "DayCare",
  //   permissions: {
  //     daycareBookings: {
  //       name: 'Daycare Bookings',
  //       value: 'daycareBookings',
  //       viewOnly: false,
  //       viewGlobally: false,
  //       create: false,
  //       edit: false,
  //       delete: false,
  //     },
  //     daycareTakers: {
  //       name: 'Daycare Taker',
  //       value: 'daycareTakerList',
  //       viewOnly: false,
  //       viewGlobally: false,
  //       add: false,
  //       edit: false,
  //       delete: false,
  //     },
  //   },
  // },
  // {
  //   service: "Grooming",
  //   permissions: {
  //     groomingBookings: {
  //       name: 'Grooming Bookings',
  //       value: 'groomingBookings',
  //       viewOnly: false,
  //       viewGlobally: false,
  //       create: false,
  //       edit: false,
  //       delete: false,
  //     },
  //     groomerList: {
  //       name: 'Groomers',
  //       value: 'groomerList',
  //       viewOnly: false,
  //       viewGlobally: false,
  //       add: false,
  //       edit: false,
  //       delete: false,
  //     },
  //     sericeFacility: {
  //       name: 'Service Facility',
  //       value: 'groomingServiceList',
  //       viewOnly: false,
  //       viewGlobally: false,
  //       add: false,
  //       edit: false,
  //       delete: false,
  //     },
  //     categoryList: {
  //       name: 'Category List',
  //       value: 'groomingCategoryList',
  //       viewOnly: false,
  //       viewGlobally: false,
  //       add: false,
  //       edit: false,
  //       delete: false,
  //     },
  //   },
  // },
  // {
  //   service: "Training",
  //   permissions: {
  //     trainingBookings: {
  //       name: 'Training Bookings',
  //       value: 'trainingBookings',
  //       viewOnly: false,
  //       viewGlobally: false,
  //       create: false,
  //       edit: false,
  //       delete: false,
  //     },
  //     trainerList: {
  //       name: 'Trainers',
  //       value: 'trainerList',
  //       viewOnly: false,
  //       viewGlobally: false,
  //       add: false,
  //       edit: false,
  //       delete: false,
  //     },
  //     sericeFacility: {
  //       name: 'Service Facility',
  //       value: 'trainingServiceList',
  //       viewOnly: false,
  //       viewGlobally: false,
  //       add: false,
  //       edit: false,
  //       delete: false,
  //     },
  //   },
  // },
  // {
  //   service: "Veterinary",
  //   permissions: {
  //     veterinaryBookings: {
  //       name: 'Veterinary Bookings',
  //       value: 'veterinaryBookings',
  //       viewOnly: false,
  //       viewGlobally: false,
  //       create: false,
  //       edit: false,
  //       delete: false,
  //     },
  //     vetenarianList: {
  //       name: 'Veterinarians',
  //       value: 'veterinarianList',
  //       viewOnly: false,
  //       viewGlobally: false,
  //       add: false,
  //       edit: false,
  //       delete: false,
  //     },
  //     sericeFacility: {
  //       name: 'Service Facility',
  //       value: 'vetServiceList',
  //       viewOnly: false,
  //       viewGlobally: false,
  //       add: false,
  //       edit: false,
  //       delete: false,
  //     },
  //     categoryList: {
  //       name: 'Category List',
  //       value: 'vetCategoryList',
  //       viewOnly: false,
  //       viewGlobally: false,
  //       add: false,
  //       edit: false,
  //       delete: false,
  //     },
  //   },
  // },
  // {
  //   service: "Walking",
  //   permissions: {
  //     walkingBookings: {
  //       name: 'Walking Bookings',
  //       value: 'walkingBookings',
  //       viewOnly: false,
  //       viewGlobally: false,
  //       create: false,
  //       edit: false,
  //       delete: false,
  //     },
  //     walkerList: {
  //       name: 'Walkers',
  //       value: 'walkerList',
  //       viewOnly: false,
  //       viewGlobally: false,
  //       add: false,
  //       edit: false,
  //       delete: false,
  //     },
  //     durationList: {
  //       name: 'Duration List',
  //       value: 'durationList',
  //       viewOnly: false,
  //       viewGlobally: false,
  //       add: false,
  //       edit: false,
  //       delete: false,
  //     },
  //   },
  // },
  // {
  //   service: "Pet Sitter",
  //   permissions: {
  //     petSttierList: {
  //       name: 'Pet Sitters',
  //       value: 'petSittersList',
  //       viewOnly: false,
  //       viewGlobally: false,
  //       create: false,
  //       edit: false,
  //       delete: false,
  //     },
  //   },
  // },
  // {
  //   service: "Pet Store",
  //   permissions: {
  //     petStoreList: {
  //       name: 'Pet Store',
  //       value: 'petStoreList',
  //       viewOnly: false,
  //       viewGlobally: false,
  //       create: false,
  //       edit: false,
  //       delete: false,
  //     },
  //   },
  // },
]);


const fetchAllServicesWithChidrenApi = async () => {
  try {
    const response = await fetchAllServicesWithChidren();
    if (response.status === 200) {
      servicesAndPermissions.value = response.data.services
    }
  } catch (error) {
    console.log(error);

  }
}

fetchAllServicesWithChidrenApi()

const isSelectAll = ref(false);
const role = ref('');
const refPermissionForm = ref();

const checkedCount = computed(() => {
  let counter = 0;
  Object.values(servicesAndPermissions.value).forEach(service => {
    Object.values(service.permissions).forEach(permission => {
      Object.entries(permission).forEach(([key, value]) => {
        if (key !== 'name' && value) counter++;
      });
    });
  });
  return counter;
});

const isIndeterminate = computed(() => {

  if (servicesAndPermissions.value.length >= 0) {

    const totalPermissions = servicesAndPermissions.value.reduce((total, service) => {
      return (
        total +
        Object.keys(service.permissions).reduce(
          (sum, key) => sum + Object.keys(service.permissions[key]).length - 1,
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
  (newVal, oldVal) => {
    // console.log('Permissions Updated:', { newVal, oldVal });
  },
  { deep: true }
);

// Watch select all toggle
watch(isSelectAll, val => {
  servicesAndPermissions.value.forEach(service => {
    Object.values(service.permissions).forEach(permission => {
      Object.keys(permission).forEach(key => {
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
  const rolePermissions = {
    role_name: role.value,
    permissions: servicesAndPermissions.value,
  };

  try {
    const res = await AddNewRole(rolePermissions);

  } catch (error) {
    console.error(error);

  }

  emit('update:rolePermissions', rolePermissions);
  emit('update:isDialogVisible', false);
  isSelectAll.value = false;
  refPermissionForm.value?.reset();
};

// Reset form
const onReset = () => {
  emit('update:isDialogVisible', false);
  isSelectAll.value = false;
  refPermissionForm.value?.reset();
};
</script>

<template>
  <VDialog :width="$vuetify.display.smAndDown ? 'auto' : 900" :model-value="props.isDialogVisible"
    @update:model-value="onReset">
    <VCard class="pa-sm-8 pa-5">
      <VCardTitle class="text-h3 mb-3">
        {{ props.rolePermissions.name ? 'Edit' : 'Add New' }} Role
      </VCardTitle>
      <VForm ref="refPermissionForm">
        <AppTextField v-model="role" label="Role Name" placeholder="Enter Role Name" />

        <div v-for="(data, index) in servicesAndPermissions" :key="index">
          <h6 class="text-h4 mt-8 mb-3">{{ data.display }}</h6>

          <VTable class="permission-table text-no-wrap">
            <!-- <tr>
              <td>Administrator Access</td>
              <td colspan="3">
                <div class="d-flex justify-end">
                  <VCheckbox v-model="isSelectAll" v-model:indeterminate="isIndeterminate" label="Select All" />
                </div>
              </td>
            </tr> -->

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
              </tr>
            </template>
          </VTable>
        </div>

        <div class="d-flex align-center justify-center gap-3 mt-6">
          <VBtn @click="onSubmit">Submit</VBtn>
          <VBtn color="secondary" variant="tonal" @click="onReset">Cancel</VBtn>
        </div>
      </VForm>
    </VCard>
  </VDialog>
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
