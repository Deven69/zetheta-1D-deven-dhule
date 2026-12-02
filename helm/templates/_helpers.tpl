{{- define "finserv-service.name" -}}
{{- default .Chart.Name .Values.service.name | trunc 63 | trimSuffix "-" }}
{{- end }}
{{- define "finserv-service.fullname" -}}
{{- default .Release.Name .Values.fullnameOverride | trunc 63 | trimSuffix "-" }}
{{- end }}
{{- define "finserv-service.labels" -}}
app.kubernetes.io/name: {{ include "finserv-service.name" . }}
app.kubernetes.io/instance: {{ .Release.Name }}
app.kubernetes.io/managed-by: {{ .Release.Service }}
finserv.io/domain: {{ .Values.service.domain | quote }}
finserv.io/env: {{ .Values.environment | quote }}
{{- end }}
