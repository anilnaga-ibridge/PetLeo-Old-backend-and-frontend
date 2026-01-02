import appConfig from "@/services/appConfig";
import data from "@/views/demos/forms/tables/data-table/datatable";
import axios from "axios";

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

export const createVeterinarian = async (data, userId) => {
  try {
    const response = await axios.post(
      `/api/auth/Service/Veterinarian/add/`,
      data,
      {
        headers: {
          Authorization: `Bearer ${accessToken}`,
          "Content-Type": "multipart/form-data",
        },
      }
    );
    return response;
  } catch (error) {
    return error;
  }
};

export const createVeterinaryBooking = async (data, userId) => {
  try {
    const response = await axios.post(
      `/api/auth/Service/Veterinary/Booking/add/`,
      data,
      {
        headers: {
          Authorization: `Bearer ${accessToken}`,
          "Content-Type": "multipart/form-data",
        },
      }
    );
    return response;
  } catch (error) {
    return error;
  }
};

export const fetchAllVeterinaryBookings = async (data, userId) => {
  try {
    const requestData = { ...data };

    // If the user role is 'subuser', add 'subuserId' to the request data
    if (appConfig.user_role === "subuser") {
      requestData.userId = appConfig.SUBUSER_ID;
      requestData.role_id = appConfig.role_id;
    } else {
      requestData.userId = appConfig.USER_ID;
    }
    const response = await axios.post(
      `/api/auth/Service/Veterinary/Booking/fetchAll/`,
      requestData,
      {
        headers: {
          Authorization: `Bearer ${accessToken}`,
          "Content-Type": "multipart/form-data",
        },
      }
    );
    return response;
  } catch (error) {
    return error;
  }
};

export const addUpdateStaffVeterinary = async (serviceDataId, data, userId) => {
  try {
    const response = await axios.post(
      `/api/auth/Service/Veterinary/service/updateStaff/?pk=${serviceDataId}`,
      { staff: data },
      {
        headers: {
          Authorization: `Bearer ${accessToken}`,
          "Content-Type": "multipart/form-data",
        },
      }
    );
    return response;
  } catch (error) {
    return error;
  }
};

export const fetchAllVeterinarians = async (userId) => {
  try {
    const response = await axios.post(
      `/api/auth/Service/Veterinarian/fetchAll/`,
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

export const fetchAllVetService = async (userId) => {
  try {
    const response = await axios.post(
      `/api/auth/Service/Veterinary/service/fetchAll/`,
      {},
      {
        headers: {
          Authorization: `Bearer ${accessToken}`,
          "Content-Type": "multipart/form-data",
        },
      }
    );
    return response;
  } catch (error) {
    return error;
  }
};

export const fetchAllSubCategoriesByCategoryGlobal = async (categoryId) => {
  try {
    const response = await axios.post(
      `/api/auth/Service/Veterinary/subcategory/byCategoryId/?category=${categoryId}`,
      {},
      {
        headers: {
          Authorization: `Bearer ${accessToken}`,
          "Content-Type": "multipart/form-data",
        },
      }
    );
    return response;
  } catch (error) {
    return error;
  }
};

export const deleteVetBooking = async (data, userId) => {
  try {
    const response = await axios.post(
      `/api/auth/Service/Veterinary/Booking/delete/?pk=${data}`,
      {},
      {
        headers: {
          Authorization: `Bearer ${accessToken}`,
          "Content-Type": "multipart/form-data",
        },
      }
    );
    return response;
  } catch (error) {
    return error;
  }
};
