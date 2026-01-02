<script setup>
import { paginationMeta } from '@/@fake-db/utils'
import { fetchAllServicesWithChidren } from '@/apiServices/StaticServices/api'
import { convertToReadableDate } from '@/dateTimeHelpers'
import { useUserListStore } from '@/views/apps/user/useUserListStore'
import AddNewRolewithServicesDrawer from '@/views/services/AddNewRolewithServicesDrawer.vue'
// import AddNewPlanDialogue from './AddNewPlanDialogue.vue'
import axios from '@axios'
import { watch, watchEffect } from 'vue'
import { VDataTableServer } from 'vuetify/labs/VDataTable'

const userListStore = useUserListStore()
const searchQuery = ref('')
const totalPage = ref(1)
const totalUsers = ref(0)
const users = ref([])
const isSnackbarVisible = ref(false);
const snackbarColor = ref('success');
const snacMsg = ref('');
const isAddNewRoleDrawerVisible = ref(false)
const isEditRoleDrawerVisible = ref(false)
const editRoleDetailedData = ref(null)
const isDeleteDialogVisible = ref(false)
const roleIdToDelete = ref(null)
const servicesChoiceData = ref([]);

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
        title: 'Title',
        key: 'title',
    },
    {
        title: 'Sub Title',
        key: 'sub_title',
    },
    {
        title: 'Updated At',
        key: 'updated_at',
    },
    {
        title: 'Created At',
        key: 'created_at',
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




const fetchAllRoles = async () => {
    try {
        const response = await axios.post(`/api/auth/RolesAndPermissions/fetchAllRoles/`, {
            q: searchQuery.value,
            options: options.value,
            page_size: options.value.itemsPerPage,
            page: options.value.page,
        },
            // {
            //     headers: {
            //         // Authorization: `Bearer ${accessToken}`,
            //         "Content-Type": "application/json",
            //     }
            // }
        );
        if (response.status === 200) {

            roles.value = response.data;
            totalUsers.value = response.data.total_count;
            totalPage.value = response.data.pages;
        }
    } catch (error) {
        console.error(error);
        handleResponseError(error)
    }
}

const FetchAllPlans = async () => {
    try {
        const response = await axios.post(`/api/auth/plans/fetchAll/`, {
            q: searchQuery.value,
            options: options.value,
            page_size: options.value.itemsPerPage,
            page: options.value.page,
        },
            // {
            //     headers: {
            //         // Authorization: `Bearer ${accessToken}`,
            //         "Content-Type": "application/json"
            //     }
            // }
        );
        if (response.status === 200) {
            users.value = response.data;
            totalUsers.value = response.data.total_count;
            totalPage.value = response.data.pages;
        }
    } catch (error) {
        console.error(error);
        handleResponseError(error)
    }
}

const switchStatus = async (item) => {
    const previousStatus = item.status;
    try {
        const response = await axios.post(`/api/auth/RolesAndPermissions/switch/?id=${item.id}`, {
            // id: item.id,
            status: item.status
        },
            // {
            //     headers: {
            //         // Authorization: `Bearer ${accessToken}`,
            //         "Content-Type": "application/json"
            //     }
            // }
        );
        if (response.status === 200) {
            handleResponseSuccess(response)
            item.status = previousStatus;
            await FetchAllPlans();
        }
    } catch (e) {
        console.error(e);
        handleResponseError(e)
    }
}

const editRole = async data => {
    editRoleDetailedData.value = data
    isAddNewRoleDrawerVisible.value = true
    isEditRoleDrawerVisible.value = true
}

const confirmDelete = (id) => {
    roleIdToDelete.value = id
    isDeleteDialogVisible.value = true
}

const deleteRole = async id => {
    if (roleIdToDelete.value) {
        await axios.post(`/api/auth/RolesAndPermissions/delete/?id=${roleIdToDelete.value}`, {
            // id: roleIdToDelete.value,

        }).then(async r => {
            if (r.status === 204) {
                handleResponseSuccess(r)
                isDeleteDialogVisible.value = false
                await FetchAllPlans()
            }
        }).catch(e => {
            console.error(e)
            handleResponseError(e)
        })
    }

}

const addNewPlan = () => {
    editRoleDetailedData.value = null
    isAddNewRoleDrawerVisible.value = true
}

const getAllMainServicesList = async (data) => {

    try {
        // const response = await fetchAllMainServicesList(data)
        const response = await fetchAllServicesWithChidren(data)
        if (response.status === 200) {
            servicesChoiceData.value = response.data.services
        }
    } catch (error) {
        console.error(error);
    }
}

watchEffect(FetchAllPlans, fetchAllRoles)

watchEffect(() => {
    getAllMainServicesList()
});

watch(isAddNewRoleDrawerVisible, (newValue, oldvalue) => {
    if (!newValue && oldvalue) {
        FetchAllPlans()
    }
})

watch([searchQuery, selectedRole, selectedPlan, selectedStatus, options], () => {
    FetchAllPlans()
})
</script>

<template>
    <section>
        <VRow>
            <VCol cols="12">
                <VCard title="Service Facility">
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
                            <VBtn prepend-icon="tabler-plus" @click="addNewPlan">
                                Add New
                            </VBtn>
                        </div>
                    </VCardText>

                    <VDivider />

                    <!-- SECTION datatable -->
                    <VDataTableServer v-model:items-per-page="options.itemsPerPage" v-model:page="options.page"
                        :items="users" :items-length="totalUsers" :headers="headers" class="text-no-wrap"
                        @update:options="options = $event">


                        <!-- User -->
                        <!-- <template #item.categoryImage="{ item }">
                            <div class="d-flex align-center">
                                <VAvatar size="34" :variant="!item.raw.categoryImage ? 'tonal' : undefined"
                                    :color="item.raw.status ? 'success' : 'error'" class="me-3">
                                    <VImg v-if="item.raw.categoryImage" :src="item.raw.categoryImage" />
                                    <span v-else>{{ avatarText(item.raw.subCategory) }}</span>
                                </VAvatar>

                                <div class="d-flex flex-column">
                                    <h6 class="text-base">
                                        <span class="text-capitalize font-weight-medium fontColor">{{
                                            item.raw.subCategory
                                            }}</span>
                                    </h6>

                                </div>
                            </div>
                        </template> -->

                        <template #item.role_name="{ item }">
                            <span class="text-capitalize font-weight-medium">{{ item.raw.role_name
                            }}</span>
                        </template>

                        <!-- <template #item.plansData.services="{ item }">
                            <span v-for="(service, index) in item.props.title.services" :key="index"
                                class="text-capitalize font-weight-medium">
                                {{ service.display }}<span v-if="index < item.props.title.services.length - 1">, </span>
                            </span>
                        </template> -->

                        <!-- Created At -->
                        <template #item.created_at="{ item }">
                            <span class="text-capitalize font-weight-medium">{{
                                convertToReadableDate(item.raw.created_at) }}</span>
                        </template>

                        <!--Updated At -->
                        <template #item.updated_at="{ item }">
                            <span class="text-capitalize font-weight-medium">{{
                                convertToReadableDate(item.raw.updated_at) }}</span>
                        </template>

                        <!-- Status -->
                        <template #item.status="{ item }">
                            <VSwitch v-model="item.raw.status" @click="switchStatus(item.raw)" />
                        </template>

                        <!-- Delete -->
                        <template #item.actions="{ item }">
                            <IconBtn @click="confirmDelete(item.raw.id)">
                                <VIcon color="error" icon="tabler-trash" />
                            </IconBtn>

                            <IconBtn @click="editRole(item.raw)">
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

                <!-- 👉 Add New User-->
                <AddNewRolewithServicesDrawer v-if="isAddNewRoleDrawerVisible"
                    v-model:isDrawerOpen="isAddNewRoleDrawerVisible"
                    :plansData="isEditRoleDrawerVisible ? editRoleDetailedData : null" :services="servicesChoiceData"
                    :roles="roles" />


                <!-- <AddNewPlanDialogue v-if="isAddNewRoleDrawerVisible"
                    v-model:isDrawerOpen="isAddNewRoleDrawerVisible"
                    :plansData="isEditRoleDrawerVisible ? editRoleDetailedData : null" :services="servicesChoiceData"
                    :categories="categoryChoiceData" @facility-data="addNewUser" :roles="roles" /> -->
            </VCol>
        </VRow>

        <VDialog v-model="isDeleteDialogVisible" max-width="400px">
            <VCard>
                <VCardTitle class="headline">Confirm Deletion</VCardTitle>
                <VCardText>Are you sure you want to delete this category?</VCardText>
                <VCardActions>
                    <VSpacer />
                    <VBtn color="primary" text @click="isDeleteDialogVisible = false">
                        Cancel
                    </VBtn>
                    <VBtn color="error" text @click="deleteRole">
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

.fontColor {
    color: black
}
</style>
