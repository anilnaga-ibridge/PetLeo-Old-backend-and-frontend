<script setup>
import { requiredValidator } from '@/@core/utils/validators';
import axios from '@axios';
import { computed, ref, watch } from 'vue';
import { VForm } from 'vuetify/components/VForm';
import appConfig from '@/services/appConfig';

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
const staff_service = ref(props.updateData ? props.updateData.staff_service : null);
const staff_role_name = ref(props.updateData ? props.updateData.staff_role_name : null);
const main_user_role = ref(props.updateData ? props.updateData.main_user_role : 'company');
const description = ref(props.updateData ? props.updateData.description : null);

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
        roleIdForUpdate.value = props.updateData.id;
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

// Get token from storage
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

const fetchAllServicesWithChidrenApi = async () => {
    console.log('api hitt');
    
    const userdata = JSON.parse(localStorage.getItem('userData') || '{}')

    if (props.updateData == null)
        try {
            const response = await axios.post(`/api/auth/SuperAdmin/Plans/fetchByPlanId/`, {},
                {
                    headers: {
                        'Authorization': `Bearer ${accessToken}`,
                        'Content-Type': 'application/json'
                    }
                }
            );
            if (response.status === 200) {
                // servicesAndPermissions.value = response.data.services;
                const allServices = response.data.services;

                if (main_user_role.value === 'company' && staff_service.value === 'all') {
                    servicesAndPermissions.value = allServices
                } else if (main_user_role.value === 'company' && staff_service.value) {
                    const matchedService = allServices.find(service => {
                        return service.name.toLowerCase() === staff_service.value.toLowerCase();
                    });
                    if (matchedService) {
                        servicesAndPermissions.value = [matchedService];
                    } else {
                        servicesAndPermissions.value = [] //No Match found
                    }
                } else if (main_user_role.value === 'individual' && staff_service.value) {
                    const matchedService = allServices.find(service => {
                        return service.name.toLowerCase() === staff_service.value.toLowerCase();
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

watch(main_user_role, (newVal) => {
    if (newVal === 'company') {
        staff_service.value = 'all';
    } else {
        staff_service.value = null; // Reset if needed
    }
});

watch([main_user_role, staff_service], () => {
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

// Submit main_user_role permissions
const onSubmit = async () => {
    refForm.value?.validate().then(async ({ valid }) => {
        if (valid) {
            const userId = appConfig.USER_ID
            emit('rolesData', {
                user: userId,
                staff_role_name: staff_role_name.value,
                staff_service: staff_service.value,
                main_user_role: main_user_role.value,
                description: description.value,
                services: servicesAndPermissions.value,
            });
            if (!isUpdate.value) {
                await axios.post('/api/auth/SuperAdmin/staff/rolesAndPermissions/create/', {
                    user: userId,
                    staff_service: staff_service.value,
                    staff_role_name: staff_role_name.value,
                    main_user_role: main_user_role.value,
                    description: description.value,
                    services: servicesAndPermissions.value,
                },
                    {
                        headers: {
                            'Authorization': `Bearer ${accessToken}`,
                            'Content-Type': 'application/json'
                        }
                    }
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
        const response = await axios.post(`/api/auth/SuperAdmin/staff/rolesAndPermissions/update/?role_id=${roleIdForUpdate.value}`, {
            staff_service: staff_service.value,
            staff_role_name: staff_role_name.value,
            main_user_role: main_user_role.value,
            description: description.value,
            services: servicesAndPermissions.value || [],
        },
            {
                headers: {
                    'Authorization': `Bearer ${accessToken}`,
                    'Content-Type': 'application/json'
                }
            }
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

const planFeatures = ref(props.updateData ? props.updateData.features : []);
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
                    {{ props.rolePermissions.name ? 'Edit' : 'Add New' }} Staff Role
                </VCardTitle>
                <VForm ref="refForm" v-model="isFormValid" @submit.prevent="onSubmit">
                    <VRow>
                        <VCol cols="12">
                            <AppTextField class="dropdown" v-model="staff_role_name" label="Enter Role"
                                :rules="[requiredValidator]">
                            </AppTextField>
                        </VCol>
                        <VCol cols="12" md="6">
                            <AppSelect class="dropdown" v-model="main_user_role" :items="role_items" item-title="title"
                                item-value="value" label="Select Role" :rules="[requiredValidator]"
                                :disabled="props.updateData ? true : false" readonly>
                            </AppSelect>
                        </VCol>

                        <VCol cols="12" md="6">
                            <AppSelect class="dropdown" v-model="staff_service" :items="serviceRoles" item-title="title"
                                item-value="value" label="Select Service" :rules="[requiredValidator]"
                                :disabled="props.updateData ? true : false">
                            </AppSelect>
                        </VCol>

                        <!-- 👉 Description -->
                        <VCol cols="12" md="12">
                            <AppTextarea v-model="description" label="Desctription" placeholder="Enter Description" />
                        </VCol>
                    </VRow>

                    <div v-for="(data, index) in servicesAndPermissions" :key="index">
                        <div class="d-flex align-center justify-between mt-4">
                            <h6 class="text-h4 m-0">{{ data.service }}</h6>
                            <VCheckbox class="ml-2" v-model="data.allSelected"
                                @change="toggleAllPermissionsForService(data)" />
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
                                        <VCheckbox v-model="permission.select" label="Select All"
                                            @change="toggleSelectAll(permission)" />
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
                <VBtn style="background-color: aliceblue;" color="primary" @click="isSnackbarVisible = false">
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