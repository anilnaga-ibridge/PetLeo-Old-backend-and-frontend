<script setup>
import { requiredValidator } from '@/@core/utils/validators';
import { fetchAllServicesWithChidren } from '@/apiServices/StaticServices/api';
import appConfig from '@/services/appConfig';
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

const role_name = ref(props.updateData ? props.updateData.role_name : null);
const role = ref(props.updateData ? props.updateData.plans.role : null);
const title = ref(props.updateData ? props.updateData.plans.title : null);
const sub_title = ref(props.updateData ? props.updateData.plans.sub_title : null);
const description = ref(props.updateData ? props.updateData.plans.description : null);
const monthlyPrice = ref(props.updateData ? props.updateData.plans.monthlyPrice : null);
const yearlyPrice = ref(props.updateData ? props.updateData.plans.yearlyPrice : null);
const coupon_discount = ref(props.updateData ? props.updateData.plans.coupon_discount : null);

const isSnackbarVisible = ref(false);
const snackbarColor = ref('success');
const snacMsg = ref('');
const isFormValid = ref(false);
const refForm = ref();
const isUpdate = ref(false);
const roleIdForUpdate = ref();
const isSelectAll = ref(false);
const role_items = ref([
  {
    title: 'Company',
    value: 'company'
  },
  {
    title: 'Individual',
    value: 'individual'
  },
]);

const serviceRoles = ref([
  {
    title: 'All',
    value: 'all'
  },
  {
    title: 'Boarding',
    value: 'boarding'
  },
  {
    title: 'Daycare',
    value: 'dayCare'
  },
  {
    title: 'Grooming',
    value: 'grooming'
  },
  {
    title: 'Pet Sitting',
    value: 'petSitting'
  },
  {
    title: 'Pet Store',
    value: 'petStore'
  },
  {
    title: 'Training',
    value: 'training'
  },
  {
    title: 'Veterinary',
    value: 'veterinary'
  },
  {
    title: 'Walking',
    value: 'walking'
  },

])

const servicesAndPermissions = ref(props.updateData ? props.updateData.services : []);

const updateData = () => {
  if (props.updateData != null) {
    isUpdate.value = true;
    roleIdForUpdate.value = props.updateData.plan_id;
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
        // servicesAndPermissions.value = response.data.services;
        const allServices = response.data.services;

        if (role.value === 'company' && role_name.value === 'all') {
          servicesAndPermissions.value = allServices
        } else if (role.value === 'individual' && role_name.value) {
          const matchedService = allServices.find(service => {
            return service.name.toLowerCase() === role_name.value.toLowerCase();
          });
          if (matchedService) {
            servicesAndPermissions.value = [matchedService];
          } else {
            servicesAndPermissions.value = [] //No Match found
          }
        } else {
          // Default fallback
          servicesAndPermissions.value = [];
        }
      }
    } catch (error) {
      console.error(error);
    }
};

watch(role, (newVal, oldVal) => {
  if (newVal === 'company') {
    role_name.value = 'all';
  } else if (newVal === 'individual' && role_name.value === 'all') {
    role_name.value = 'boarding';
  }
});
 
const filteredServiceRoles = computed(() => {
  if (role.value === 'individual') {
    return serviceRoles.value.filter(item => item.value !== 'all');
  }
  return serviceRoles.value;
});

watch([role, role_name], (newVal, oldVal) => {
  fetchAllServicesWithChidrenApi();
})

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
  (newVal, oldVal) => {
    // console.log('Permissions Updated:', { newVal, oldVal });
  },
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

// Get token from storage
// let accessToken;

// if (appConfig.user_role != 'superAdmin') {
//   const rawToken = localStorage.getItem('accessToken');
//   if (!rawToken) {
//     throw new Error('No access token found');
//   }

//   // Parse token (handle cases where it's stored as JSON string)
//   try {
//     accessToken = JSON.parse(rawToken);
//   } catch (e) {
//     accessToken = rawToken; // If it's not JSON, use directly
//   }
// }

// Submit role permissions
const onSubmit = async () => {
  refForm.value?.validate().then(async ({ valid }) => {
    if (valid) {
      emit('rolesData', {
        role_name: role_name.value,
        role: role.value,
        title: title.value,
        sub_title: sub_title.value,
        description: description.value,
        coupon_discount: coupon_discount.value,
        features: planFeatures.value,
        monthlyPrice: monthlyPrice.value,
        yearlyPrice: yearlyPrice.value,
        services: servicesAndPermissions.value,
      });
      if (!isUpdate.value) {
        await axios.post('/api/auth/SuperAdmin/Plans/add/', {
          role_name: role_name.value,
          role: role.value,
          title: title.value,
          sub_title: sub_title.value,
          description: description.value,
          monthlyPrice: monthlyPrice.value,
          yearlyPrice: yearlyPrice.value,
          features: planFeatures.value,
          coupon_discount: coupon_discount.value,
          // planPeriod: planPeriod.value,
          services: servicesAndPermissions.value,
        }).then((response) => {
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
    const response = await axios.post(`/api/auth/SuperAdmin/Plans/update/?plan_id=${roleIdForUpdate.value}`, {

      role_name: role_name.value,
      role: role.value,
      title: title.value,
      sub_title: sub_title.value,
      description: description.value,
      features: planFeatures.value,
      monthlyPrice: monthlyPrice.value,
      yearlyPrice: yearlyPrice.value,
      coupon_discount: coupon_discount.value,
      services: servicesAndPermissions.value || [],
    },
      // {
      //   headers: {
      //     // Authorization: `Bearer ${accessToken}`,
      //     "Content-Type": "application/json",
      //      "user-role": appConfig.user_role, 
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
  refForm.value?.reset();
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

const toggleAllPermissionsForService = (service) => {
  const toggleState = service.allSelected;
  service.permissions.forEach(permission => {
    permission.viewOnly = toggleState;
    permission.viewGlobally = toggleState;
    permission.create = toggleState;
    permission.edit = toggleState;
    permission.delete = toggleState;
    permission.select = toggleState;
  });
};

const planFeatures = ref(props.updateData ? props.updateData.plans.features : []);
const newPlanFeatures = ref([]);

const filteredItems = computed(() => {
  // Filter out items that are already in planFeatures to prevent duplicates
  return newPlanFeatures.value.filter((item) => !planFeatures.value.includes(item) && item !== "");
});

const addChip = (value) => {
  // Add the value to planFeatures if it's not already present
  if (value && !planFeatures.value.includes(value)) {
    planFeatures.value.push(value);
    newPlanFeatures.value = filteredItems.value;  // Update newPlanFeatures based on filteredItems
  }
};

const removeChip = (value) => {
  planFeatures.value = planFeatures.value.filter((item) => item !== value);
  newPlanFeatures.value.push(value);
};
</script>


<template>
  <section>
    <VDialog persistent :width="$vuetify.display.smAndDown ? 'auto' : 900" :model-value="props.isDialogVisible"
      max-width="900" @update:model-value="onReset">
      <DialogCloseBtn @click="$emit('update:isDialogVisible', false)" />

      <VCard class="pa-sm-8 pa-5">
        <VCardTitle class="text-h3 mb-3">
          {{ props.rolePermissions.name ? 'Edit' : 'Add New' }} Plan
        </VCardTitle>
        <VForm ref="refForm" v-model="isFormValid" @submit.prevent="onSubmit">
          <VRow>
            <VCol cols="12" md="6">
              <AppSelect class="dropdown" v-model="role" :items="role_items" item-title="title" item-value="value"
                label="Select Role" :rules="[requiredValidator]" :disabled="props.updateData ? true : false">
              </AppSelect>
            </VCol>

            <VCol cols="12" md="6">
              <AppSelect class="dropdown" v-model="role_name" :items="filteredServiceRoles" item-title="title"
                item-value="value" label="Select Service" :rules="[requiredValidator]"
                :disabled="props.updateData ? true : false" :item-disabled="isItemDisabled">
              </AppSelect>
            </VCol>

            <!-- 👉 Plan Title -->
            <VCol cols="12" md="6">
              <AppTextField v-model="title" label="Plan Title" placeholder="Enter Plan-Title" :rules="[requiredValidator]"/>
            </VCol>

            <!-- 👉 Plan Sub-Title -->
            <VCol cols="12" md="6">
              <AppTextField v-model="sub_title" label="Plan Sub-Title" placeholder="Enter Plan Sub-title" :rules="[requiredValidator]"/>
            </VCol>

            <!-- 👉 Price -->
            <VCol cols="12" md="6">
              <AppTextField v-model="monthlyPrice" label="Price/Month" placeholder="Enter Price/Month" :rules="[requiredValidator]"/>
            </VCol>

            <VCol cols="12" md="6">
              <AppTextField v-model="yearlyPrice" label="Price/Year" placeholder="Enter Price/Year" :rules="[requiredValidator]"/>
            </VCol>

            <!-- 👉 Description -->
            <VCol cols="12" md="12">
              <AppTextarea v-model="description" label="Desctription" placeholder="Enter Description" />
            </VCol>
            <VCol cols="12" md="12">
              <AppCombobox v-model="planFeatures" chips planFeatures closable-chips clear-icon="tabler-circle-x"
                multiple closable-planFeatures :newPlanFeatures="filteredItems" label="Features">

                <template #append>
                  <VBtn class="mb-3" @click="addChip($event.target.value)">
                    Add</VBtn>
                </template>
              </AppCombobox>
            </VCol>

          </VRow>

          <div v-for="(data, index) in servicesAndPermissions" :key="index">
            <div class="d-flex align-center justify-between mt-4">
              <h6 class="text-h4 m-0">{{ data.service }}</h6>
              <VCheckbox class="ml-2" v-model="data.allSelected" @change="toggleAllPermissionsForService(data)" />
            </div>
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
            <VBtn @click="onSubmit">Submit</VBtn>
            <VBtn color="secondary" variant="tonal" @click="onReset">Cancel</VBtn>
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
    border-block-end: 1px solid rgba(var(--v-border-color), var(--v-border-opacity)) !important;
    padding-block: 0.5rem !important;

    .v-checkbox {
      min-inline-size: 4.75rem !important;
    }

    &:not(:first-child) {
      padding-inline: 0.5rem !important;
    }

    .v-label {
      white-space: nowrap !important;
    }
  }
}
</style>


<!-- <script setup>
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

const role_name = ref()
const isSnackbarVisible = ref(false);
const snackbarColor = ref('success');
const snacMsg = ref('');
const isFormValid = ref(false)
const refForm = ref()
const isUpdate = ref(false)

const isSelectAll = ref(false);
const role = ref('');
const refPermissionForm = ref();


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


const fetchAllServicesWithChidrenApi = async () => {
  try {
    const response = await fetchAllServicesWithChidren();
    if (response.status === 200) {
      console.log('fetchAllServicesWithChidrenApi', response.data);
      servicesAndPermissions.value = response.data.services

    }
  } catch (error) {
    console.log(error);

  }
}

fetchAllServicesWithChidrenApi()


const checkedCount = computed(() => {
  let counter = 0;
  Object.values(servicesAndPermissions.value).forEach(service => {
    Object.values(service.permissions).forEach(permission => {
      Object.entries(permission).forEach(([key, value]) => {
        console.log('key != && value',);

        if (key !== 'name' && value) counter++;
      });
    });
  });
  return counter;
});

// const isIndeterminate = computed(() => {

//   if (servicesAndPermissions.value.length >= 0) {

//     const totalPermissions = servicesAndPermissions.value.reduce((total, service) => {
//       return (
//         total +
//         Object.keys(service.permissions).reduce(
//           (sum, key) => sum + Object.keys(service.permissions[key]).length - 1,
//           0
//         )
//       );
//     }, 0);
//     return checkedCount.value > 0 && checkedCount.value < totalPermissions;
//   }
// });

// Watch for changes in servicesAndPermissions

const isIndeterminate = computed(() => {
  const totalPermissions = servicesAndPermissions.value.reduce((total, service) => {
    return total + Object.keys(service.permissions).length;
  }, 0);

  return checkedCount.value > 0 && checkedCount.value < totalPermissions;
});

watch(
  servicesAndPermissions,
  (newVal, oldVal) => {
    console.log('Updated Permissions:', newVal);
  },
  { deep: true }
);

// Watch select all toggle
// watch(isSelectAll, val => {
//   servicesAndPermissions.value.forEach(service => {
//     Object.values(service.permissions).forEach(permission => {
//       Object.keys(permission).forEach(key => {
//         if (key !== 'name') permission[key] = val;
//       });
//     });
//   });
// });

watch(isSelectAll, (val) => {
  servicesAndPermissions.value.forEach((service) => {
    Object.values(service.permissions).forEach((permission) => {
      // Directly update the values within each permission object
      for (const key in permission) {
        if (key !== 'name' && Object.prototype.hasOwnProperty.call(permission, key)) {
          permission[key] = val;
        }
      }
    });
  });
});

// Watch indeterminate status
watch(isIndeterminate, () => {
  if (!isIndeterminate.value) isSelectAll.value = false;
});

// Submit role permissions
// const onSubmit = async () => {
//   const rolePermissions = {
//     role_name: role.value,
//     permissions: servicesAndPermissions.value,
//   };

//   try {
//     const res = await AddNewRole(rolePermissions);
//     console.log("ADD NEW ROLE RES", res);

//   } catch (error) {
//     console.error(error);

//   }

//   emit('update:rolePermissions', rolePermissions);
//   emit('update:isDialogVisible', false);
//   isSelectAll.value = false;
//   refPermissionForm.value?.reset();
// };

// Reset form


const onSubmit = async () => {
  refForm.value?.validate().then(async ({ valid }) => {
    if (valid) {
      emit('rolesData', {
        role_name: role_name.value,
        services: servicesAndPermissions.value,
      })
      if (!isUpdate.value) {
        await axios.post('/api/auth/Roles/add/', {
          role_name: role_name.value,
          services: servicesAndPermissions.value,
        }, console.log('role_name, services', role_name.value, servicesAndPermissions.value)
        ).then((response) => {
          if (response.status === 201) {
            isUpdate.value = false
            closeNavigationDrawer()
            handleResponseSuccess(response)
          }
        }).catch((e) => {
          console.error(e);
          handleResponseError(e)
        })
      } else {
        // await onUpdateRole()
        return null
      }
    }
  })
}

const onUpdateRole = async () => {
  // let serviceIds = servicesData.value.map(service => service.id)
  let serviceIds = servicesData.value.map(service => service.id)

  console.log('serviceIds', serviceIds);
  // console.log('serviceDATA',servicesData.value);

  try {
    const response = await axios.post(`/api/auth/Roles/update/?pk=${props.rolesData.id}`, {
      role_name: role_name.value,
      service_ids: serviceIds[0] == null || serviceIds[0] == undefined ? servicesData.value : serviceIds,
      status: status.value,
    },
    )
    if (response.status === 200) {
      handleResponseSuccess(response)
      closeNavigationDrawer()
    }
  } catch (error) {
    handleResponseError(error)
  }
}

const handleDrawerModelValueUpdate = val => {
  emit('update:isDrawerOpen', val)
}


const onReset = () => {
  emit('update:isDialogVisible', false);
  isSelectAll.value = false;
  refPermissionForm.value?.reset();
};
</script> -->
