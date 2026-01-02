import appConfig from "@/services/appConfig";
import axios from "@axios";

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

export const fetchAllMainServicesList = async (data) => {
  try {
    const response = await axios.post(
      `/api/auth/SuperAdmin/StaticServices/services/forDropdown/`,
      data,
      {
        headers: {
          Authorization: `Bearer ${accessToken}`,
          "Content-Type": "application/json",
        },
      }
    );
    return response;
  } catch (error) {
    return error;
  }
};

export const fetchAllServicesWithChidren = async () => {
  try {
    const response = await axios.post(
      `/api/auth/SuperAdmin/StaticServices/services/children/`,
      {},
      {
        headers: {
          Authorization: `Bearer ${accessToken}`,
          "Content-Type": "application/json",
        },
      }
    );
    return response;
  } catch (error) {
    return error;
  }
};

export const AddNewRole = async (data) => {
  try {
    const response = await axios.post(
      `/api/auth/RolesAndPermissions/add/`,
      data,
      {
        headers: {
          Authorization: `Bearer ${accessToken}`,
          "Content-Type": "application/json",
        },
      }
    );
    return response;
  } catch (error) {
    return error;
  }
};

export const UpdateRolesAndPermissions = async (data) => {
  try {
    const response = await axios.post(
      `/api/auth/RolesAndPermissions/update/?role_id=${role_id}`,
      data,
      {
        headers: {
          Authorization: `Bearer ${accessToken}`,
          "Content-Type": "application/json",
        },
      }
    );
    return response;
  } catch (error) {
    return error;
  }
};

export const deleteRoleWithPermissions = async (data) => {
  try {
    const response = await axios.post(
      `/api/auth/RolesAndPermissions/delete/?role_id=${role_id}`,
      data,
      {
        headers: {
          Authorization: `Bearer ${accessToken}`,
          "Content-Type": "application/json",
        },
      }
    );
    return response;
  } catch (error) {
    return error;
  }
};

export const fetchAllRolesAndPermissions = async (data) => {
  try {
    const response = await axios.post(
      `/api/auth/RolesAndPermissions/fetchAllRoles/`,
      data,
      {
        headers: {
          Authorization: `Bearer ${accessToken}`,
          "Content-Type": "application/json",
        },
      }
    );
    return response;
  } catch (error) {
    return error;
  }
};

export const fetchAllPlansWithRolesAndPermissions = async () => {
  try {
    const response = await axios.post(
      `/api/auth/ServiceProvider/plans/fetchAllByUserRole/`,
      {
        headers: {
          Authorization: `Bearer ${accessToken}`,
          "Content-Type": "application/json",
        },
      }
    );
    return response;
  } catch (error) {
    return error;
  }
};
