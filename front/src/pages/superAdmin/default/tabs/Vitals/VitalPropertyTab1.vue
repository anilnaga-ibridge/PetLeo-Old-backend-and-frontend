<script setup>
import { avatarText } from '@/@core/utils/formatters'
import { paginationMeta } from '@/@fake-db/utils'
import { fetchAllMainServicesList } from '@/apiServices/StaticServices/api'
// import AddNewVitalsPropertyDrawer from '@/views/superAdmin/AddNewVitalsPropertyDrawer.vue'
// import AddNewVitalsPropertyDialog from '@/views/superAdmin/AddNewVitalsPropertyDialog.vue'

import { useUserListStore } from '@/views/apps/user/useUserListStore'
import axios from '@axios'
import { watch } from 'vue'
import { VDataTableServer } from 'vuetify/labs/VDataTable'
import AddNewDynamicPropertyDialog from '@/views/superAdmin/AddNewDynamicPropertyDialog.vue'

const userListStore = useUserListStore()
const searchQuery = ref('')
const selectedRole = ref()
const selectedPlan = ref()
const selectedStatus = ref()
const totalPage = ref(1)
const totalUsers = ref(0)
const users = ref([])
const serviceItems = ref([])
const snacMsg = ref('')
const isSnackbarVisible = ref(false)
const snackbarColor = ref('success')

const vitalsPropertyIdToDelete = ref()
const isDeleteDialogVisible = ref(false)
const editVitalsPropertyData = ref(null)

const isAddNewVitalsPropertyDialogVisible = ref(false)
const isEditVitalsPropertyDialogVisible = ref(false)

const options = ref({
    page: 1,
    itemsPerPage: 10,
    sortBy: [],
    groupBy: [],
    search: undefined,
})

// Headers
const headers = [
    {
        title: 'Property Name',
        key: 'name',
    },
    {
        title: 'Property Units',
        key: 'unit',
    },
    {
        title: 'Input Type',
        key: 'input_type',
    },
    // {
    //     title: 'Contact',
    //     key: 'contact',
    // },
    // {
    //     title: 'Documents',
    //     key: 'is_allFields_verified'
    // },
    // {
    //     title: 'Status',
    //     key: 'status',
    // },
    {
        title: 'Actions',
        key: 'actions',
        sortable: false,
    },
]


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

const fetchAllVitalsProperties = async () => {
    try {
        const response = await axios.post(`/api/auth/SuperAdmin/dynamic/property/fetchByModule/`, {
            module: 'vitals',
            q: searchQuery.value,
            status: selectedStatus.value,
            plan: selectedPlan.value,
            role: selectedRole.value,
            options: options.value,
            page_size: options.value.itemsPerPage || 10,
            page: options.value.page || 1,
        })
        if (response.status === 200) {
            users.value = response.data.results
            totalUsers.value = response.data.total_count;
            totalPage.value = response.data.pages;
        }
    } catch (error) {
        handleResponseError(error)
        console.log(error);
    }
}


// const fetchAllVitalsProperties = async () => {
//     try {
//         const response = await axios.post(`/api/auth/SuperAdmin/vitals/property/fetchAll/`, {

//             q: searchQuery.value,
//             status: selectedStatus.value,
//             plan: selectedPlan.value,
//             role: selectedRole.value,
//             options: options.value,
//             page_size: options.value.itemsPerPage || 10,
//             page: options.value.page || 1,
//         });
//         if (response.status === 200) {
//             console.log('ress', response.data);
            
//             users.value = response.data.results;
//             // users.value = data;
//             totalUsers.value = response.data.total_count;
//             totalPage.value = response.data.pages;
//         }

//         // totalUsers.value = data.count;
//     } catch (error) {
//         handleResponseError(error)
//         console.log(error);
//     }
// };

watch(fetchAllVitalsProperties)

const editVitalsProperty = async data => {
    editVitalsPropertyData.value = data

    // isAddNewVitalsPropertyDrawerVisible.value = true
    // isEditVitalsPropertyDrawerVisible.value = true

    isAddNewVitalsPropertyDialogVisible.value = true
    isEditVitalsPropertyDialogVisible.value = true
}

const confirmDelete = (data) => {
    
    vitalsPropertyIdToDelete.value = data.id
    isDeleteDialogVisible.value = true
}

const deleteVitalsProperty = async (id) => {
    if (vitalsPropertyIdToDelete.value) {
        try {
            const response = await axios.post(`/api/auth/SuperAdmin/dynamic/property/delete/?propertyId=${vitalsPropertyIdToDelete.value}`, {
            })
            if (response.status == 204) {
                isDeleteDialogVisible.value = false
                await fetchAllVitalsProperties()
                handleResponseSuccess(response)

            }
        } catch (error) {
            handleResponseError(error)
            console.log(error);
        }
    }
}

// 👉 search filters
const roles = [
    {
        title: 'Company',
        value: 'company',
    },
    {
        title: 'Individual',
        value: 'individual',
    },
    // {
    //     title: 'Editor',
    //     value: 'editor',
    // },
    // {
    //     title: 'Maintainer',
    //     value: 'maintainer',
    // },
    // {
    //     title: 'Subscriber',
    //     value: 'subscriber',
    // },
]

const plans = [
    {
        title: 'Basic',
        value: 'basic',
    },
    {
        title: 'Gold',
        value: 'gold',
    },
    {
        title: 'Premium',
        value: 'premium',
    },
    // {
    //     title: 'Team',
    //     value: 'team',
    // },
]

const status = [
    {
        title: 'Pending',
        value: 'pending',
    },
    {
        title: 'Active',
        value: 'active',
    },
    {
        title: 'Inactive',
        value: 'in_active',
    },
]

const addNewVitalProperty = () => {
    editVitalsPropertyData.value = null;
    isAddNewVitalsPropertyDialogVisible.value = true
}

watch(isAddNewVitalsPropertyDialogVisible, (newValue, oldvalue) => {
    if (!newValue == oldvalue) {
        fetchAllVitalsProperties()
    }
})
</script>

<template>
    <section>
        <VRow>
            <VCol cols="12">
                <VCard title="Search Filter">
                    <!-- 👉 Filters -->
                    <VCardText class="d-flex flex-wrap py-4 gap-4">
                        <div class="me-3 d-flex gap-3">
                            <AppSelect :model-value="options.itemsPerPage" :items="[
                                { value: 10, title: '10' },
                                { value: 25, title: '25' },
                                { value: 50, title: '50' },
                                { value: 100, title: '100' },
                                { value: -1, title: 'All' },
                            ]" style="width: 6.25rem !important;"
                                @update:model-value="options.itemsPerPage = parseInt($event, 10)" />
                        </div>
                        <VSpacer />


                        <div class="app-user-search-filter d-flex align-center flex-wrap gap-4">
                            
                        
                            <!-- 👉 Select Role -->
                           <div style="inline-size: 10rem !important;">
                                <AppSelect v-model="selectedUnit" placeholder="Select Units" :items="units" item-title="title" item-value="value" clearable
                                    clear-icon="tabler-x" />
                           </div>
                            <!-- 👉 Select Plan -->
                           <div style="inline-size: 12rem !important;">
                                <AppSelect v-model="selectedPlan" placeholder="Select Input Type" :items="input_types"  item-title="title" item-value="value" clearable
                                    clear-icon="tabler-x" />
                           </div>

                           <div style="inline-size: 10rem !important;">
                                <AppTextField v-model="searchQuery" placeholder="Search" density="compact" />
                           </div>

                           <div>
                                <VBtn prepend-icon="tabler-plus" @click="addNewVitalProperty()">
                                    Add New Property
                                </VBtn>
                            </div>

                      
                        </div>
                    </VCardText>

                    <VDivider />

                    <!-- SECTION datatable -->
                    <VDataTableServer v-model:items-per-page="options.itemsPerPage" v-model:page="options.page"
                        :items="users" :items-length="totalUsers" :headers="headers" class="text-no-wrap"
                        @update:options="options = $event">


                        <!-- Plan -->
                        <template #item.name="{ item }">
                            <div class="d-flex align-center gap-4">
                                <VChip label color="warning" class="text-capitalize">{{ item.raw.name }}</VChip>
                            </div>
                        </template>

                        <!-- 👉 Role -->
                        <template #item.unit="{ item }">
                            <div class="d-flex align-center gap-4">
                                <span class="text-capitalize">{{ item.raw.unit }}</span>
                            </div>
                        </template>


                        <!-- <template #item.allUsersWithRoleData="{ item }">
                            <span class="text-capitalize font-weight-medium">
                                {{ item.raw.serviceDuration?.length }}
                            </span>
                            <VTooltip location="top">
                                <template #activator="{ props }">

                                    <VChip class="icon-badge" color="primary" style="margin-left: 45px;">
                                        <VIcon v-bind="props" class="text-capitalize font-weight-medium"
                                            icon="tabler-eye-filled" @click="ViewServices(item.raw.allUsersWithRoleData.role.services.map(service =>
                                                service.display).join(', '))" color="primary">
                                        </VIcon>
                                    </VChip>
                                </template>
                                <span>Click to View Services</span>
                            </VTooltip>
                        </template> -->


                        <!-- <template #item.services_details="{ item }">
                            <span class="text-capitalize font-weight-medium" style="padding: 10px !important;">
                            </span>
                            <VTooltip location="top">
                                <template #activator="{ props }">
                                    <VChip class="icon-badge" color="primary">
                                        <VIcon v-bind="props" class="text-capitalize font-weight-medium"
                                            icon="tabler-eye-filled" @click="ViewServices(item.raw.services_details)"
                                            color="primary">
                                        </VIcon>
                                    </VChip>
                                </template>
                                <span>Click to View Services</span>
                            </VTooltip>
                        </template> -->


                        <!-- <template #item.allUsersWithRoleData="{ item }">
                            <div class="d-flex align-center gap-4">
                                <span class="text-capitalize">
                                    {{ item.raw.allUsersWithRoleData.role.services.map(service =>
                                        service.display).join(', ') }}</span>
                            </div>
                        </template> -->

                        <template #item.input_type="{ item }">
                            <span class="text-capitalize font-weight-medium">{{ item.raw.input_type }}</span>
                        </template>

                        <!-- <template #item.is_allFields_verified="{ item }">
                            <VIcon start
                                :icon="item.raw.is_allFields_verified ? 'tabler-folder-check' : 'tabler-folder-x'"
                                :class="item.raw.is_allFields_verified ? 'icongreen' : 'iconred'" />
                            <VChip size="small" label :class="item.raw.is_allFields_verified ? 'icongreen' : 'iconred'"
                                class="text-capitalize font-weight-medium">{{
                                    item.raw.is_allFields_verified ? 'Submit' : 'Not submit' }}</VChip>
                        </template> -->

                        <!-- Status -->
                        <!-- <template #item.status="{ item }">
                            <VChip
                                :color="item.raw.status.replace(/[^a-zA-Z ]/g, '').toLowerCase() === 'active' ? 'primary' : item.raw.status.replace(/[^a-zA-Z ]/g, '').toLowerCase() === 'in active' ? 'warning' : 'tonal'"
                                size="small" label class="text-capitalize">
                                {{item.raw.status.replace(/[^a-zA-Z ]/g, '').replace(/\b\w/g, c => c.toUpperCase())}}
                            </VChip>

                        </template> -->

                        <!-- Actions -->
                        <template #item.actions="{ item }">
                            <IconBtn @click="confirmDelete(item.raw)">
                                <VIcon color="error" icon="tabler-trash" />
                            </IconBtn>

                            <IconBtn @click="editVitalsProperty(item.raw)">
                                <VIcon color="primary" icon="tabler-edit" />
                            </IconBtn>

                            <!-- <VBtn icon variant="text" size="small" color="medium-emphasis">
                                <VIcon size="24" icon="tabler-dots-vertical" />

                                <VMenu activator="parent">
                                    <VList>
                                        <VListItem :to="{ name: 'apps-user-view-id', params: { id: item.raw.id } }">
                                            <template #prepend>
                                                <VIcon icon="tabler-eye" />
                                            </template>

<VListItemTitle>View</VListItemTitle>
</VListItem>

<VListItem link>
    <template #prepend>
                                                <VIcon icon="tabler-pencil" />
                                            </template>
    <VListItemTitle>Edit</VListItemTitle>
</VListItem>

<VListItem @click="deleteVitalsProperty(item.raw.id)">
    <template #prepend>
                                                <VIcon icon="tabler-trash" />
                                            </template>
    <VListItemTitle>Delete</VListItemTitle>
</VListItem>
</VList>
</VMenu>
</VBtn> -->
                        </template>

                        <!-- pagination -->
                        <template #bottom>
                            <VDivider />
                            <div
                                class="d-flex align-center justify-sm-space-between justify-center flex-wrap gap-3 pa-5 pt-3">
                                <p class="text-sm text-disabled mb-0">
                                    {{ paginationMeta(options, totalUsers) }}
                                </p>

                                <VPagination v-model="options.page"
                                    :length="Math.ceil(totalUsers / options.itemsPerPage)"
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
                    </VDataTableServer>
                    <!-- SECTION -->
                </VCard>

                <AddNewDynamicPropertyDialog v-if="isAddNewVitalsPropertyDialogVisible" v-model:isDialogOpen="isAddNewVitalsPropertyDialogVisible"
                :propertyData="isEditVitalsPropertyDialogVisible ? editVitalsPropertyData : null"
                 propertyType="vitals"/>

                <viewServiceOfServiceProviderDrawer v-if="isShowServiceDurationDrawerOpen"
                    v-model:isDrawerOpen="isShowServiceDurationDrawerOpen" :services_details="servicesDetails" />
            </VCol>
        </VRow>

        <VDialog v-model="isDeleteDialogVisible" max-width="400px">
            <VCard>
                <VCardTitle class="headline">Confirm Deletion</VCardTitle>
                <VCardText>Are you sure you want to delete this boarder?</VCardText>
                <VCardActions>
                    <VSpacer />
                    <VBtn color="primary" text @click="isDeleteDialogVisible = false">
                        Cancel
                    </VBtn>
                    <VBtn color="error" text @click="deleteVitalsProperty">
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
.app-user-search-filter {
    inline-size: 31.6rem;
}

.text-capitalize {
    text-transform: capitalize;
}

.user-list-name:not(:hover) {
    color: rgba(var(--v-theme-on-background), var(--v-medium-emphasis-opacity));
}

.icongreen {
    // color: rgb(10, 241, 10)
    color: #28C76F !important;
}

.iconred {
    color: red !important;
}
</style>
