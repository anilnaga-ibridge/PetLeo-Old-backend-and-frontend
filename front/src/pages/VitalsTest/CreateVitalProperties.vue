<script setup>
import { paginationMeta } from '@/@fake-db/utils'
import AddNewVitalsPropertyDrawer from '@/pages/VitalsTest/AddNewVitalsPropertyDrawer.vue'
import axios from '@axios'
import { watch } from 'vue'
import { VDataTableServer } from 'vuetify/labs/VDataTable'

const searchQuery = ref('')
const selectedRole = ref()
const selectedPlan = ref()
const selectedStatus = ref()
const totalPage = ref(1)
const totalUsers = ref(0)
const users = ref([])
const snacMsg = ref('')
const isSnackbarVisible = ref(false)
const snackbarColor = ref('success')

const vitalsPropertyIdToDelete = ref()
const isDeleteDialogVisible = ref(false)
const isAddNewVitalsPropertyDrawerVisible = ref(false)
const editVitalsPropertyData = ref(null)
const isEditVitalsPropertyDrawerVisible = ref(false)
const isShowServiceDurationDrawerOpen = ref(false);
const servicesDetails = ref([])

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
        const response = await axios.post(`/api/auth/SuperAdmin/vitals/property/fetchAll/`, {

            q: searchQuery.value,
            status: selectedStatus.value,
            plan: selectedPlan.value,
            role: selectedRole.value,
            options: options.value,
            page_size: options.value.itemsPerPage || 10,
            page: options.value.page || 1,
        });
        if (response.status === 200) {
            users.value = response.data.results;
            // users.value = data;
            totalUsers.value = response.data.total_count;
            totalPage.value = response.data.pages;
        }

        // totalUsers.value = data.count;
    } catch (error) {
        handleResponseError(error)
        console.log(error);
    }
};

const editVitalsProperty = async data => {
    editVitalsPropertyData.value = data
    isAddNewVitalsPropertyDrawerVisible.value = true
    isEditVitalsPropertyDrawerVisible.value = true
}

const confirmDelete = (data) => {

    vitalsPropertyIdToDelete.value = data.id
    isDeleteDialogVisible.value = true
}

const deleteVitalsProperty = async (id) => {
    if (vitalsPropertyIdToDelete.value) {
        try {
            const response = await axios.post(`/api/auth/SuperAdmin/vitals/property/delete/?vitalPropertyId=${vitalsPropertyIdToDelete.value}`, {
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

const roles = [
    {
        title: 'Company',
        value: 'company',
    },
    {
        title: 'Individual',
        value: 'individual',
    },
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

const addNewUser = () => {
    editVitalsPropertyData.value = null;
    isAddNewVitalsPropertyDrawerVisible.value = true;
}

// 👉 List
const userListMeta = [
    {
        icon: 'tabler-user',
        color: 'primary',
        title: 'Session',
        stats: '21,459',
        percentage: +29,
        subtitle: 'Total Users',
    },
    {
        icon: 'tabler-user-plus',
        color: 'error',
        title: 'Paid Users',
        stats: '4,567',
        percentage: +18,
        subtitle: 'Last week analytics',
    },
    {
        icon: 'tabler-user-check',
        color: 'success',
        title: 'Active Users',
        stats: '19,860',
        percentage: -14,
        subtitle: 'Last week analytics',
    },
    {
        icon: 'tabler-user-exclamation',
        color: 'warning',
        title: 'Pending Users',
        stats: '237',
        percentage: +42,
        subtitle: 'Last week analytics',
    },
]

watch(fetchAllVitalsProperties)
watch(isAddNewVitalsPropertyDrawerVisible, (newValue, oldvalue) => {
    if (!newValue == oldvalue) {
        fetchAllVitalsProperties()
    }
})
watch(isShowServiceDurationDrawerOpen, (newValue, oldvalue) => {
    if (newValue != oldvalue) {
        fetchAllVitalsProperties();
    }
})
</script>

<template>
    <section>
        <VRow>
            <VCol v-for="meta in userListMeta" :key="meta.title" cols="12" sm="6" lg="3">
                <VCard>
                    <VCardText class="d-flex justify-space-between">
                        <div>
                            <span>{{ meta.title }}</span>
                            <div class="d-flex align-center gap-2 my-1">
                                <h6 class="text-h4">
                                    {{ meta.stats }}
                                </h6>
                                <span :class="meta.percentage > 0 ? 'text-success' : 'text-error'">( {{ meta.percentage
                                    > 0 ? '+' : '' }} {{ meta.percentage }}%)</span>
                            </div>
                            <span>{{ meta.subtitle }}</span>
                        </div>

                        <VAvatar rounded variant="tonal" :color="meta.color" :icon="meta.icon" />
                    </VCardText>
                </VCard>
            </VCol>

            <VCol cols="12">
                <VCard title="Search Filter">
                    <!-- 👉 Filters -->
                    <VCardText>
                        <VRow>
                            <!-- 👉 Select Role -->
                            <VCol cols="12" sm="4">
                                <AppSelect v-model="selectedRole" label="Select Role" :items="roles" clearable
                                    clear-icon="tabler-x" />
                            </VCol>
                            <!-- 👉 Select Plan -->
                            <VCol cols="12" sm="4">
                                <AppSelect v-model="selectedPlan" label="Select Plan" :items="plans" clearable
                                    clear-icon="tabler-x" />
                            </VCol>
                            <!-- 👉 Select Status -->
                            <VCol cols="12" sm="4">
                                <AppSelect v-model="selectedStatus" label="Select Status" :items="status" clearable
                                    clear-icon="tabler-x" />
                            </VCol>
                        </VRow>
                    </VCardText>

                    <VDivider />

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
                            <!-- 👉 Search  -->
                            <div style="inline-size: 10rem !important;">
                                <AppTextField v-model="searchQuery" placeholder="Search" density="compact" />
                            </div>

                            <!-- 👉 Export button -->
                            <VBtn variant="tonal" color="secondary" prepend-icon="tabler-screen-share">
                                Export
                            </VBtn>

                            <!-- 👉 Add user button -->
                            <VBtn prepend-icon="tabler-plus" @click="addNewUser()">
                                Add New User
                            </VBtn>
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

                        <template #item.input_type="{ item }">
                            <span class="text-capitalize font-weight-medium">{{ item.raw.input_type }}</span>
                        </template>

                        <!-- Actions -->
                        <template #item.actions="{ item }">
                            <IconBtn @click="confirmDelete(item.raw)">
                                <VIcon color="error" icon="tabler-trash" />
                            </IconBtn>

                            <IconBtn @click="editVitalsProperty(item.raw)">
                                <VIcon color="primary" icon="tabler-edit" />
                            </IconBtn>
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

                <!-- 👉 Add New User -->
                <AddNewVitalsPropertyDrawer v-if="isAddNewVitalsPropertyDrawerVisible"
                    v-model:isDrawerOpen="isAddNewVitalsPropertyDrawerVisible"
                    :propertyData="isEditVitalsPropertyDrawerVisible ? editVitalsPropertyData : null"
                    @user-data="addNewUser" />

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
    inline-size: 31.6rem !important;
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
