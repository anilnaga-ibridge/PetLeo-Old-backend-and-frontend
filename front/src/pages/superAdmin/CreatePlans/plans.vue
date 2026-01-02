<script setup>
import { paginationMeta } from '@/@fake-db/utils'
import AddEditRoleDialog from '@/pages/superAdmin/CreatePlans/AddEditRoleDialog.vue'
import { VDataTableServer } from 'vuetify/labs/VDataTable'
import axios from '@axios'
import { watch, watchEffect } from 'vue'
import appConfig from '@/services/appConfig'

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
const plansAndpermissionsData = ref([])
const planIdToDelete = ref(null)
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
        title: 'Plan',
        key: 'plans.title',
    },
    {
        title: 'Role',
        key: 'plans.role',
    },
    {
        title: 'Price/Month',
        key: 'plans.monthlyPrice',
    },
    {
        title: 'Price/Year',
        key: 'plans.yearlyPrice',
    },
    {
        title: 'Status',
        key: 'status',
    },
    {
        title: 'Actions',
        key: 'actions',
        sortable: false,
    },
]

const roles = [
    {
        title: 'Company',
        value: 'company'
    },
    {
        title: 'Individual',
        value: 'individual'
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

const fetchAllPlansAndPermissionsAPI = async () => {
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
        const response = await axios.post(`/api/auth/SuperAdmin/Plans/fetchAllPlans/`, { data },
            {
                headers: {
                    Authorization: `Bearer ${accessToken}`,
                    "Content-Type": "application/json"
                }
            }
        )
        if (response.status === 200) {
            plansAndpermissionsData.value = response.data.plans
            totalUsers.value = response.data.total_count;
            totalPage.value = response.data.pages;
        }
    } catch (error) {
        console.log(error);

    }
}

const confirmDelete = (id) => {
    planIdToDelete.value = id
    isDeleteDialogVisible.value = true
}

const deleteRolewithPermissionsAPI = async () => {
    if (planIdToDelete.value) {
        await axios.post(`/api/auth/SuperAdmin/Plans/delete/?plan_id=${planIdToDelete.value}`, {
            // id: PetSitterIdToDelete.value,

        },
            // {
            //     headers: {
            //         // Authorization: `Bearer ${accessToken}`,
            //         "Content-Type": "application/json"
            //     }
            // }
        ).then(r => {
            if (r.status === 204) {
                handleResponseSuccess(r)
                isDeleteDialogVisible.value = false
                fetchAllPlansAndPermissionsAPI()
            }
        }).catch(e => {
            console.error(e)
            handleResponseError(e)
        })
    }

}

const switchStatus = async (item) => {
    const previousStatus = item.status;
    await axios.post(`/api/auth/SuperAdmin/Plans/switch/?plan_id=${item.plan_id}`, {
        status: item.status,

    },
        // {
        //     headers: {
        //         // Authorization: `Bearer ${accessToken}`,
        //         "Content-Type": "application/json"
        //     }
        // }
    ).then(r => {
        if (r.status === 204) {
            handleResponseSuccess(r)
            // isDeleteDialogVisible.value = false
            fetchAllPlansAndPermissionsAPI()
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

const addNewRole = () => {
    updateRoleData.value = null;
    isAddRoleDialogVisible.value = true
}

watch(isAddRoleDialogVisible, (newValue, oldValue) => {
    if (!newValue == oldValue) {
        fetchAllPlansAndPermissionsAPI();
    }
})

watch([searchQuery, selectedRole, selectedPlan, selectedStatus, options], () => {
    fetchAllPlansAndPermissionsAPI()
})

watchEffect(() => {
    fetchAllPlansAndPermissionsAPI()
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
                    <VSelect v-model="selectedRole" label="Select Role" :items="roles" item-title="title"
                        item-value="value" density="compact" clearable clear-icon="tabler-x"
                        style="width: 10rem !important;" />
                    <!-- 👉 Search  -->
                    <AppTextField v-model="searchQuery" placeholder="Search" density="compact"
                        style="width: 12.5rem !important;" />

                    <VBtn @click="addNewRole">Add New Plan</VBtn>
                </div>
            </VCardText>

            <VDivider />

            <!-- SECTION datatable -->
            <VDataTableServer v-model:items-per-page="options.itemsPerPage" v-model:page="options.page"
                :items="plansAndpermissionsData" :items-length="totalUsers" :headers="headers" class="text-no-wrap"
                @update:options="options = $event">

                <template #item.plans.title="{ item }">
                    <div class="d-flex align-center gap-4" chips>
                        <VChip label class="text-body-1 font-weight-medium" color="primary">
                            {{ item.raw.plans.title.charAt(0).toUpperCase() === item.raw.plans.title.charAt(0)
                                ? item.raw.plans.title
                                : item.raw.plans.title.charAt(0).toUpperCase() + item.raw.plans.title.slice(1)
                            }}
                        </VChip>
                    </div>
                </template>

                <template #item.plans.monthlyPrice="{ item }">
                    <div class="d-flex align-center gap-4">
                        <span class="text-body-1 font-weight-medium">₹ {{ item.raw.plans.monthlyPrice }}</span>
                    </div>
                </template>

                <template #item.plans.yearlyPrice="{ item }">
                    <div class="d-flex align-center gap-4">
                        <span class="text-body-1 font-weight-medium">₹ {{ item.raw.plans.yearlyPrice }}</span>
                    </div>
                </template>

                <!-- Role -->
                <template #item.plans.role="{ item }">
                    <div class="d-flex align-center gap-4">
                        <VChip label class="text-body-1 font-weight-medium" color="warning">
                            {{ item.raw.plans.role.charAt(0).toUpperCase() === item.raw.plans.role.charAt(0)
                                ? item.raw.plans.role
                                : item.raw.plans.role.charAt(0).toUpperCase() + item.raw.plans.role.slice(1)
                            }}
                        </VChip>
                    </div>
                </template>

                <!-- Status -->
                <template #item.status="{ item }">
                    <VSwitch v-model="item.raw.status" @update:model-value="switchStatus(item.raw)" />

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
                    <IconBtn @click="confirmDelete(item.raw.plan_id)">
                        <VIcon color="error" icon="tabler-trash" />
                    </IconBtn>

                    <IconBtn @click="editRole(item.raw)">
                        <VIcon color="primary" icon="tabler-edit" />
                    </IconBtn>
                </template>
            </VDataTableServer>
            <!-- SECTION -->
        </VCard>


        <AddEditRoleDialog v-if="isAddRoleDialogVisible" v-model:is-dialog-visible="isAddRoleDialogVisible"
            :update-data="updateRoleData ?? null" />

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
                <VBtn style="background-color: aliceblue !important;" color="primary"
                    @click="isSnackbarVisible = false">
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
