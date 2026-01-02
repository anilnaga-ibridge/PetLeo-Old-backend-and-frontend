<script setup>
import { paginationMeta } from '@/@fake-db/utils'
import { VDataTableServer } from 'vuetify/labs/VDataTable'
import axios from '@axios'
import { watch, watchEffect } from 'vue'
import appConfig from '@/services/appConfig'
import { convertToReadableDate } from '@/dateTimeHelpers'
import NewAddEditStaffDialogue from './NewAddEditStaffDialog.vue'

const searchQuery = ref('')
const selectedRole = ref()
const selectedPlan = ref()
const selectedStatus = ref()
const totalPage = ref(1)
const totalUsers = ref(0)
const isSnackbarVisible = ref(false);
const snackbarColor = ref('success');
const snacMsg = ref('');
const isAddRoleDialogVisible = ref(false)
const staffRolesPermissionsData = ref([])
const staffRoleIdToDelete = ref(null)
const isDeleteDialogVisible = ref(false)
const updateRoleData = ref(null)


const options = ref({
    page: 1,
    itemsPerPage: 10,
    sortBy: [],
    groupBy: [],
    search: undefined,
})

const headers = [
    {
        title: 'Service',
        key: 'staff_service',
    },
        {
        title: 'Role',
        key: 'staff_role_name',
    },
    {
        title: 'Description',
        key: 'description',
    },
    {
        title: 'Created At',
        key: 'created_at',
    },
    {
        title: 'Status',
        key: 'is_active',
    },
    {
        title: 'Blocked',
        key: 'blocked',
    },
    {
        title: 'Actions',
        key: 'actions',
        sortable: false,
    },
]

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
// let accessToken;
// if (appConfig.user_role != 'superAdmin') {
//     const rawToken = localStorage.getItem('accessToken');
//     if (!rawToken) {
//       throw new Error('No access token found');
//     }

//     // Parse token (handle cases where it's stored as JSON string)
//     try {
//       accessToken = JSON.parse(rawToken);
//     } catch (e) {
//       accessToken = rawToken; // If it's not JSON, use directly
//     }
// }
    
const fetchStaffRolesAndPermissions = async () => {
    let data = {
        q: searchQuery.value,
        status: selectedStatus.value,
        plan: selectedPlan.value,
        role: selectedRole.value,
        options: options.value,
        page_size: options.value.itemsPerPage,
        page: options.value.page,
    }
    try {
        const response = await axios.post(`/api/auth/SuperAdmin/staff/rolesAndPermissions/fetchByUserId/?user_id=${appConfig.USER_ID}`, data, 
            {
        // headers: {
        //   'Authorization': `Bearer ${accessToken}`,
        //   'Content-Type': 'application/json'
        // }
      }
        )
        if (response.status === 200) {
            
            staffRolesPermissionsData.value = response.data.roles
            totalUsers.value = response.data.total_count;
            totalPage.value = response.data.pages;
        }
    } catch (error) {
        console.log(error);

    }
}

const confirmDelete = (id) => {
    staffRoleIdToDelete.value = id
    isDeleteDialogVisible.value = true
}

const deleteRolewithPermissionsAPI = async () => {
    if (staffRoleIdToDelete.value) {
        await axios.post(`/api/auth/SuperAdmin/staff/rolesAndPermissions/delete/?role_id=${staffRoleIdToDelete.value}`, {
            // id: PetSitterIdToDelete.value,

        }, 
    // {
    //     headers: {
    //       'Authorization': `Bearer ${accessToken}`,
    //       'Content-Type': 'application/json'
    //     }
    //   }
    
    ).then(r => {
            if (r.status === 204) {
                handleResponseSuccess(r)
                isDeleteDialogVisible.value = false
                fetchStaffRolesAndPermissions()
            }
        }).catch(e => {
            console.error(e)
            handleResponseError(e)
        })
    }

}

const switchStatus = async (item) => {
    const previousStatus = item.status;
        await axios.post(`/api/auth/Plans/switch/?plan_id=${item.plan_id}`, 
        {status: item.status}, 
    // {
    //     headers: {
    //       'Authorization': `Bearer ${accessToken}`,
    //       'Content-Type': 'application/json'
    //     }
    //   }
    ).then(r => {
            if (r.status === 204) {
                handleResponseSuccess(r)
                // isDeleteDialogVisible.value = false
                fetchStaffRolesAndPermissions()
            }
        }).catch(e => {
            console.error(e)
            item.status = previousStatus;
            handleResponseError(e)
        })
}

const editRole = (data) => {
    updateRoleData.value = data;
    isAddRoleDialogVisible.value = true;
}

const addNewRole = (data)=>{
    updateRoleData.value = null;
    isAddRoleDialogVisible.value = true
}

watch(fetchStaffRolesAndPermissions)

watch(isAddRoleDialogVisible, (newValue, oldValue) => {
    if (!newValue == oldValue) {
        fetchStaffRolesAndPermissions();
    }
})

watch([searchQuery, selectedRole, selectedPlan, selectedStatus, options], () => {
  fetchStaffRolesAndPermissions()
})
</script>

<template>
    <section>
        <VCard>
            <VCardText class="d-flex flex-wrap gap-4">
                <AppSelect :model-value="options.itemsPerPage" :items="[
                    { value: 10, title: '10' },
                    { value: 25, title: '25' },
                    { value: 50, title: '50' },
                    { value: 100, title: '100' },
                    { value: -1, title: 'All' },
                ]" style="width: 5rem !important;" @update:model-value="options.itemsPerPage = parseInt($event, 10)" />

                <VSpacer />

                <div class="d-flex align-center flex-wrap gap-4">
                    <VSelect v-model="selectedRole" label="Select Role" :items="roles" item-title="title" item-value="value" density="compact" clearable
                        clear-icon="tabler-x" style="width: 10rem !important;" />
                    <!-- 👉 Search  -->
                    <AppTextField v-model="searchQuery" placeholder="Search" density="compact"
                        style="width: 12.5rem !important;" />

                    <VBtn @click="addNewRole">Add New Plan</VBtn>

                    <!-- 👉 Add user button -->
                    
                </div>
            </VCardText>

            <VDivider />

            <!-- SECTION datatable -->
            <VDataTableServer v-model:items-per-page="options.itemsPerPage" v-model:page="options.page"
                :items="staffRolesPermissionsData" :items-length="totalUsers" :headers="headers" class="text-no-wrap"
                @update:options="options = $event">

                <template #item.staff_service="{ item }">
                    <div class="d-flex align-center gap-4" chips>
                        <VChip label class="text-body-1 font-weight-medium" color="primary">
                            {{ item.raw.staff_service.charAt(0).toUpperCase() === item.raw.staff_service.charAt(0) 
                                ? item.raw.staff_service
                                : item.raw.staff_service.charAt(0).toUpperCase() + item.raw.staff_service.slice(1) 
                            }}
                        </VChip>
                    </div>
                </template>

                <template #item.Description="{ item }">
                    <div class="d-flex align-center gap-4">
                        <span class="text-body-1 font-weight-medium">₹ {{ item.raw.description }}</span>
                    </div>
                </template>

                <template #item.created_at="{ item }">
                    <div class="d-flex align-center gap-4">
                        <span class="text-body-1 font-weight-medium">{{ convertToReadableDate(item.raw.created_at) }}</span>
                    </div>
                </template>

                <!-- Role -->
                <template #item.is_active="{ item }">
                    <div class="d-flex align-center gap-4">
                        <VChip label class="text-body-1 font-weight-medium" :color="item.raw.is_active ? 'success' : 'error'">
                            {{ item.raw.is_active ? 'Active' : 'In-active' }}
                            </VChip>
                    </div>
                </template>

                <!-- Status -->
                <template #item.blocked="{ item }">
                    <VSwitch v-model="item.raw.blocked" @update:model-value="switchStatus(item.raw)" />
                </template>

                <template #bottom>
                    <VDivider />

                    <div class="d-flex align-center justify-sm-space-between justify-center flex-wrap gap-3 pa-5 pt-3">
                        <p class="text-sm text-disabled mb-0">
                            {{ paginationMeta(options, totalUsers) }}
                        </p>

                        <VPagination v-model="options.page" :length="Math.ceil(totalUsers / options.itemsPerPage)"
                            :total-visible="$vuetify.display.xs ? 1 : Math.ceil(totalUsers / options.itemsPerPage)">
                            <template #prev="slotProps">
                                <VBtn variant="tonal" color="default" v-bind="slotProps" :icon="false">
                                    Previous
                                </VBtn>
                            </template>

                            <template #next="slotProps">
                                <VBtn variant="tonal" color="default" v-bind="slotProps" :icon="false">
                                    Next
                                </VBtn>
                            </template>
                        </VPagination>
                    </div>
                </template>

                <!-- Actions -->
                <template #item.actions="{ item }">
                    <IconBtn @click="confirmDelete(item.raw.id)">
                        <VIcon color="error" icon="tabler-trash" />
                    </IconBtn>

                    <IconBtn @click="editRole(item.raw)">
                        <VIcon color="primary" icon="tabler-edit" />
                    </IconBtn>
                </template>
            </VDataTableServer>
            <!-- SECTION -->
        </VCard>

        <NewAddEditStaffDialogue v-if="isAddRoleDialogVisible" v-model:is-dialog-visible="isAddRoleDialogVisible"
            :update-data="updateRoleData ?? null"/>

        <VDialog v-model="isDeleteDialogVisible" max-width="400px">
            <VCard>
                <VCardTitle class="headline">Confirm Deletion</VCardTitle>
                <VCardText>Are you sure you want to delete this boarder?</VCardText>
                <VCardActions>
                    <VSpacer />
                    <VBtn color="primary" text @click="isDeleteDialogVisible = false">
                        Cancel
                    </VBtn>
                    <VBtn color="error" text @click="deleteRolewithPermissionsAPI">
                        Delete
                    </VBtn>
                </VCardActions>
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
.text-capitalize {
    text-transform: capitalize;
}

.user-list-name:not(:hover) {
    color: rgba(var(--v-theme-on-background), var(--v-medium-emphasis-opacity));
}
</style>
