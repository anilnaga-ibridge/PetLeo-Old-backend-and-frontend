<script setup>
import { paginationMeta } from '@/@fake-db/utils'
import { fetchPermissions, hasPermission } from '@/apiServices/assignRolesAndPermissions'
import { convertToReadableDate } from '@/dateTimeHelpers'
import appConfig from '@/services/appConfig'
import AddNewGroomingCategoryDrawer from '@/views/services/Grooming/AddNewGroomingCategoryDrawer.vue'
import axios from '@axios'
import { avatarText } from '@core/utils/formatters'
import { watch } from 'vue'
import { VDataTableServer } from 'vuetify/labs/VDataTable'


const searchQuery = ref('')
const selectedRole = ref()
const selectedPlan = ref()
const selectedStatus = ref()
const totalPage = ref(1)
const totalUsers = ref(0)
const users = ref([])
const isSnackbarVisible = ref(false);
const snackbarColor = ref('success');
const snacMsg = ref('');

const isAddNewGroomingCategoryDrawerVisible = ref(false)
const isEditGroomingCategoryDrawerVisible = ref(false)
const editGroomingCategoryData = ref(null)
const isDeleteDialogVisible = ref(false)
const groomingCategoryIdTodelete = ref(null)

const route = useRoute()

const filterPermissions = fetchPermissions(route)
const canCreate = hasPermission('create');
const canEdit = hasPermission('edit');
const canDelete = hasPermission('delete');
const canViewOnly = hasPermission('viewOnly');
const canViewGlobally = hasPermission('viewGlobally');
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
        title: 'Name',
        key: 'categoryName',
    },
    {
        title: 'Updated At',
        key: 'updatedAt',
    },
    {
        title: 'Created At',
        key: 'createdAt',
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

const fetchAllGroomingCategories = async () => {
    try {
        const response = await axios.post(`/api/auth/Service/Grooming/Category/fetchAll/`, {
            q: searchQuery.value,
            status: selectedStatus.value,
            plan: selectedPlan.value,
            user_role: selectedRole.value,
            options: options.value,
            page_size: options.value.itemsPerPage,
            page: options.value.page,
        },
            {
                headers: {
                    Authorization: `Bearer ${accessToken}`,
                    'Content-Type': 'multipart/form-data'
                },
            }
        );
        if (response.status === 200) {
            users.value = response.data.categories;
            totalUsers.value = response.data.totalUsers
            options.value.page = response.data.page

        }
    } catch (error) {
        console.error(error);
        handleResponseError(error)
    }
}

const switchStatus = async (item) => {
    const previousStatus = item.status;
    try {
        const response = await axios.post(`/api/auth/Service/Grooming/Category/switch/?id=${item.id}`, {
            // id: item.id,
            status: item.status
        },
            {
                headers: {
                    Authorization: `Bearer ${accessToken}`,
                    'Content-Type': 'multipart/form-data'
                },
            }
        );
        if (response.status === 200) {
            handleResponseSuccess(response)
            // await fetchAllGroomingCategories();
        }
    } catch (e) {
        console.error(e);
        item.status = previousStatus;
        handleResponseError(e)
    }
}

const editGroomingCategory = async data => {
    editGroomingCategoryData.value = data;
    isAddNewGroomingCategoryDrawerVisible.value = true;
    isEditGroomingCategoryDrawerVisible.value = true;
}

const confirmDelete = (id) => {
    groomingCategoryIdTodelete.value = id
    isDeleteDialogVisible.value = true
}

const deleteGroomingCategory = async id => {
    if (groomingCategoryIdTodelete.value) {
        await axios.post(`/api/auth/Service/Grooming/Category/delete/?id=${groomingCategoryIdTodelete.value}`, {
            // id: groomingCategoryIdTodelete.value,
        },
            {
                headers: {
                    Authorization: `Bearer ${accessToken}`,
                    'Content-Type': 'multipart/form-data'
                },
            }
        ).then(async r => {
            if (r.status === 204) {
                isDeleteDialogVisible.value = false
                handleResponseSuccess(r)
                await fetchAllGroomingCategories()
            }
        }).catch(e => {
            console.error(e)
            handleResponseError(e)
        })
    }

}

const addNewGroomingCategory = () => {
    editGroomingCategoryData.value = true
    isAddNewGroomingCategoryDrawerVisible.value = true
}

watch(fetchAllGroomingCategories)

watch(isAddNewGroomingCategoryDrawerVisible, (newValue, oldvalue) => {
    if (!newValue && oldvalue) {
        fetchAllGroomingCategories()
    }
})

watch([searchQuery, selectedPlan, selectedRole, selectedStatus, options], () => {
    fetchAllGroomingCategories()
})

</script>

<template>
    <section>
        <VRow>
            <VCol cols="12">
                <VCard title="Categories And Sub-Categories">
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
                            <VBtn prepend-icon="tabler-plus" @click="addNewGroomingCategory" :disabled="!canCreate">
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
                        <template #item.categoryName="{ item }">
                            <div class="d-flex align-center">
                                <VAvatar size="34" :variant="!item.raw.avatar ? 'tonal' : undefined"
                                    :color="item.raw.status ? 'success' : 'error'" class="me-3">
                                    <VImg v-if="item.raw.avatar" :src="item.raw.avatar" />
                                    <span v-else>{{ avatarText(item.raw.categoryName) }}</span>
                                </VAvatar>

                                <!-- <div class="d-flex flex-column">
                                    <h6 class="text-base">
                                        <span class="text-capitalize font-weight-medium fontColor">{{ item.raw.categoryName
                                            }}</span>
                                    </h6>
                                </div> -->
                                <RouterLink
                                    :to="{ name: 'services-Grooming-id', params: { id: item.raw.id }, query: { userId: route.query.userId } }"
                                    class="text-capitalize font-weight-medium">
                                    {{ item.raw.categoryName }}
                                </RouterLink>
                            </div>
                        </template>

                        <!-- Created At -->
                        <template #item.createdAt="{ item }">
                            <span class="text-capitalize font-weight-medium">{{
                                convertToReadableDate(item.raw.createdAt) }}</span>
                        </template>

                        <!--Updated At -->
                        <template #item.updatedAt="{ item }">
                            <span class="text-capitalize font-weight-medium">{{
                                convertToReadableDate(item.raw.updatedAt) }}</span>
                        </template>

                        <!-- Status -->
                        <template #item.status="{ item }">
                            <VSwitch v-model="item.raw.status" @update:model-value="switchStatus(item.raw)"
                                :disabled="!canEdit" />
                        </template>

                        <!-- Delete -->
                        <template #item.actions="{ item }">
                            <IconBtn @click="confirmDelete(item.raw.id)" :disabled="!canDelete">
                                <VIcon color="error" icon="tabler-trash" />
                            </IconBtn>

                            <IconBtn @click="editGroomingCategory(item.raw)" :disabled="!canEdit">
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

                <AddNewGroomingCategoryDrawer v-if="isAddNewGroomingCategoryDrawerVisible"
                    v-model:isDrawerOpen="isAddNewGroomingCategoryDrawerVisible"
                    :categoryEditData="isEditGroomingCategoryDrawerVisible ? editGroomingCategoryData : null"
                    :services="servicesChoiceData" :userId="appConfig.USER_ID" />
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
                    <VBtn color="error" text @click="deleteGroomingCategory">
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
