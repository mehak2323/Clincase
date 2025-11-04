// API service for backend communication

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:5000/api';

interface ApiResponse<T> {
  success: boolean;
  data?: T;
  error?: string;
}

interface Document {
  id: string;
  filename: string;
  size: number;
  processed: boolean;
}

interface TestCase {
  id: string;
  title: string;
  description: string;
  category: string;
  priority: "High" | "Medium" | "Low";
  compliance: string[];
  steps: string[];
  expectedResults: string[];
}

export const api = {
  // Health check
  async healthCheck(): Promise<ApiResponse<{ status: string; message: string }>> {
    try {
      const response = await fetch(`${API_BASE_URL}/health`);
      const data = await response.json();
      return { success: response.ok, data };
    } catch (error) {
      return { success: false, error: error instanceof Error ? error.message : 'Unknown error' };
    }
  },

  // Upload a file
  async uploadFile(file: File): Promise<ApiResponse<{ documentId: string; filename: string; message: string }>> {
    try {
      const formData = new FormData();
      formData.append('file', file);

      const response = await fetch(`${API_BASE_URL}/upload`, {
        method: 'POST',
        body: formData,
      });

      const data = await response.json();
      
      if (!response.ok) {
        return { success: false, error: data.error || 'Upload failed' };
      }

      return { success: true, data };
    } catch (error) {
      return { success: false, error: error instanceof Error ? error.message : 'Upload failed' };
    }
  },

  // Get all documents
  async getDocuments(): Promise<ApiResponse<Document[]>> {
    try {
      const response = await fetch(`${API_BASE_URL}/documents`);
      const data = await response.json();
      
      if (!response.ok) {
        return { success: false, error: data.error || 'Failed to fetch documents' };
      }

      return { success: true, data: data.documents || [] };
    } catch (error) {
      return { success: false, error: error instanceof Error ? error.message : 'Failed to fetch documents' };
    }
  },

  // Generate test cases
  async generateTestCases(
    documentId?: string,
    requirements?: string,
    generateDatasets?: boolean,
    includeTraceability?: boolean
  ): Promise<ApiResponse<TestCase[]>> {
    try {
      const response = await fetch(`${API_BASE_URL}/generate-test-cases`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          documentId,
          requirements,
          generateDatasets,
          includeTraceability,
        }),
      });

      const data = await response.json();
      
      if (!response.ok) {
        return { success: false, error: data.error || 'Failed to generate test cases' };
      }

      return { success: true, data: data.testCases || [] };
    } catch (error) {
      return { success: false, error: error instanceof Error ? error.message : 'Failed to generate test cases' };
    }
  },

  // Get test cases for a document
  async getTestCases(documentId: string): Promise<ApiResponse<TestCase[]>> {
    try {
      const response = await fetch(`${API_BASE_URL}/test-cases/${documentId}`);
      const data = await response.json();
      
      if (!response.ok) {
        return { success: false, error: data.error || 'Failed to fetch test cases' };
      }

      return { success: true, data: data.testCases || [] };
    } catch (error) {
      return { success: false, error: error instanceof Error ? error.message : 'Failed to fetch test cases' };
    }
  },
};

